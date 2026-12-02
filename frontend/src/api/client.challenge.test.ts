import React from 'react';
import { describe, it, expect } from 'vitest';
import { http, HttpResponse } from 'msw';
import { renderHook, waitFor } from '@testing-library/react';
import { QueryClientProvider } from '@tanstack/react-query';
import { apiGet, ApiError } from './client';
import { useHealth } from './useHealth';
import { server } from '../test/server';
import { createTestQueryClient } from '../test/utils';

describe('Empirical Challenge: client.ts & ApiError', () => {
  // --------------------------------------------------------------------------
  // Group 1: Non-JSON errors (HTML 502/504 gateway timeouts, plain text)
  // --------------------------------------------------------------------------
  describe('Group 1: Non-JSON error responses', () => {
    it('handles HTML 502 Bad Gateway with statusText', async () => {
      server.use(
        http.get('/api/test-html-502/', () => {
          return new HttpResponse('<html><body>502 Bad Gateway</body></html>', {
            status: 502,
            statusText: 'Bad Gateway',
            headers: { 'Content-Type': 'text/html; charset=utf-8' },
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-html-502/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      expect(caught).toBeInstanceOf(Error);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(502);
      expect(apiErr.detail).toBe('Bad Gateway');
      expect(apiErr.message).toBe('Bad Gateway');
    });

    it('handles HTML 504 Gateway Timeout (detail captures statusText or fallback)', async () => {
      server.use(
        http.get('/api/test-html-504-statustext/', () => {
          return new HttpResponse('<html><body>504 Gateway Time-out</body></html>', {
            status: 504,
            statusText: 'Gateway Timeout',
            headers: { 'Content-Type': 'text/html' },
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-html-504-statustext/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(504);
      expect(apiErr.detail).toBe('Gateway Timeout');
    });

    it('falls back to "HTTP error <status>" when statusText is empty (e.g. status 599)', async () => {
      server.use(
        http.get('/api/test-status-599-no-statustext/', () => {
          return new HttpResponse('custom error', {
            status: 599,
            statusText: '',
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-status-599-no-statustext/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(599);
      expect(apiErr.detail).toBe('HTTP error 599');
    });

    it('handles plain text 500 Internal Server Error without throwing syntax error', async () => {
      server.use(
        http.get('/api/test-text-500/', () => {
          return new HttpResponse('Internal Server Error: Database connection refused', {
            status: 500,
            statusText: 'Internal Server Error',
            headers: { 'Content-Type': 'text/plain' },
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-text-500/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(500);
      expect(apiErr.detail).toBe('Internal Server Error');
    });
  });

  // --------------------------------------------------------------------------
  // Group 2: Empty body or JSON without a detail key
  // --------------------------------------------------------------------------
  describe('Group 2: Empty body and malformed/non-detail JSON', () => {
    it('handles completely empty response body on HTTP 503', async () => {
      server.use(
        http.get('/api/test-empty-503/', () => {
          return new HttpResponse(null, {
            status: 503,
            statusText: 'Service Unavailable',
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-empty-503/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(503);
      expect(apiErr.detail).toBe('Service Unavailable');
    });

    it('handles completely empty response body on HTTP 500', async () => {
      server.use(
        http.get('/api/test-empty-500-no-statustext/', () => {
          return new HttpResponse('', {
            status: 500,
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-empty-500-no-statustext/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(500);
      expect(apiErr.detail).toBe('Internal Server Error');
    });

    it('handles empty JSON object {} on HTTP 400', async () => {
      server.use(
        http.get('/api/test-empty-json-400/', () => {
          return HttpResponse.json({}, { status: 400, statusText: 'Bad Request' });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-empty-json-400/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(400);
      expect(apiErr.detail).toBe('Bad Request');
    });

    it('handles JSON object with alternative error key (e.g. { error: "unauthorized" })', async () => {
      server.use(
        http.get('/api/test-alt-key-401/', () => {
          return HttpResponse.json(
            { error: 'unauthorized', code: 'token_expired' },
            { status: 401, statusText: 'Unauthorized' },
          );
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-alt-key-401/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(401);
      expect(apiErr.detail).toBe('Unauthorized');
    });

    it('handles JSON with non-string detail (e.g. DRF list or object detail)', async () => {
      server.use(
        http.get('/api/test-drf-list-detail/', () => {
          return HttpResponse.json(
            { detail: ['Item 1 invalid', 'Item 2 invalid'] },
            { status: 400, statusText: 'Bad Request' },
          );
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-drf-list-detail/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(400);
      // Ensures detail remains string and does not crash or assign array to string-typed field
      expect(typeof apiErr.detail).toBe('string');
      expect(apiErr.detail).toBe('Bad Request');
    });

    it('handles JSON with string literal body', async () => {
      server.use(
        http.get('/api/test-json-string/', () => {
          return HttpResponse.json('Specific error message', {
            status: 422,
            statusText: 'Unprocessable Entity',
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-json-string/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(422);
      expect(apiErr.detail).toBe('Specific error message');
    });

    it('handles JSON with null body on error (null object safety check)', async () => {
      server.use(
        http.get('/api/test-json-null/', () => {
          return HttpResponse.json(null, {
            status: 404,
            statusText: 'Not Found',
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-json-null/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(404);
      expect(apiErr.detail).toBe('Not Found');
    });

    it('handles JSON with number or boolean literal body', async () => {
      server.use(
        http.get('/api/test-json-number/', () => {
          return HttpResponse.json(500, {
            status: 500,
            statusText: 'Internal Server Error',
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-json-number/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(500);
      expect(apiErr.detail).toBe('Internal Server Error');
    });

    it('handles JSON array on error (e.g. [{ error: "x" }])', async () => {
      server.use(
        http.get('/api/test-json-array/', () => {
          return HttpResponse.json([{ error: 'failed' }], {
            status: 400,
            statusText: 'Bad Request',
          });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-json-array/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      const apiErr = caught as ApiError;
      expect(apiErr.status).toBe(400);
      expect(apiErr.detail).toBe('Bad Request');
    });
  });

  // --------------------------------------------------------------------------
  // Group 3: Network failure (TypeError fetch rejected & AbortSignal)
  // --------------------------------------------------------------------------
  describe('Group 3: Network failure and aborted requests', () => {
    it('propagates TypeError when fetch encounters network failure (HttpResponse.error())', async () => {
      server.use(
        http.get('/api/test-network-failure/', () => {
          return HttpResponse.error();
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-network-failure/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeDefined();
      expect(caught).toBeInstanceOf(TypeError);
      expect(caught).toBeInstanceOf(Error);
      expect(caught).not.toBeInstanceOf(ApiError);
    });

    it('propagates DOMException / AbortError when AbortSignal triggers', async () => {
      const controller = new AbortController();
      controller.abort();

      await expect(apiGet('/api/test-aborted/', { signal: controller.signal })).rejects.toThrow();
    });

    it('ensures useHealth hook transitions to isError state on network failure', async () => {
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.error();
        }),
      );

      const queryClient = createTestQueryClient();
      const wrapper = ({ children }: { children: React.ReactNode }) =>
        React.createElement(QueryClientProvider, { client: queryClient }, children);

      const { result } = renderHook(() => useHealth(), {
        wrapper,
      });

      await waitFor(() => expect(result.current.isError).toBe(true));
      expect(result.current.data).toBeUndefined();
      expect(result.current.error).toBeInstanceOf(TypeError);
    });
  });

  // --------------------------------------------------------------------------
  // Group 4: Prototype chain and instanceof ApiError checks
  // --------------------------------------------------------------------------
  describe('Group 4: Prototype chain integrity', () => {
    it('verifies prototype chain of directly instantiated ApiError', () => {
      const err = new ApiError(404, 'Not Found');

      expect(err).toBeInstanceOf(ApiError);
      expect(err).toBeInstanceOf(Error);
      expect(err.name).toBe('ApiError');
      expect(err.message).toBe('Not Found');
      expect(err.status).toBe(404);
      expect(apiGet).toBeDefined();

      // Object prototype checks
      expect(Object.getPrototypeOf(err)).toBe(ApiError.prototype);
      expect(Object.getPrototypeOf(ApiError.prototype)).toBe(Error.prototype);
      expect(err.stack).toBeDefined();
      expect(typeof err.stack).toBe('string');
    });

    it('verifies prototype chain of ApiError thrown across async promise boundary in apiGet', async () => {
      server.use(
        http.get('/api/test-prototype-check/', () => {
          return HttpResponse.json({ detail: 'Forbidden resource' }, { status: 403 });
        }),
      );

      let caught: unknown;
      try {
        await apiGet('/api/test-prototype-check/');
      } catch (err) {
        caught = err;
      }

      expect(caught).toBeInstanceOf(ApiError);
      expect(caught).toBeInstanceOf(Error);
      expect(Object.getPrototypeOf(caught)).toBe(ApiError.prototype);

      const apiErr = caught as ApiError;
      expect(apiErr.name).toBe('ApiError');
      expect(apiErr.status).toBe(403);
      expect(apiErr.detail).toBe('Forbidden resource');
      expect(apiErr.message).toBe('Forbidden resource');
    });

    it('allows catch blocks with instanceof discriminating between ApiError and generic Error', async () => {
      server.use(
        http.get('/api/test-discriminator-api-error/', () => {
          return HttpResponse.json({ detail: 'conflict' }, { status: 409 });
        }),
        http.get('/api/test-discriminator-network-error/', () => {
          return HttpResponse.error();
        }),
      );

      let isApiError = false;
      let isNetworkError = false;

      try {
        await apiGet('/api/test-discriminator-api-error/');
      } catch (err) {
        if (err instanceof ApiError) {
          isApiError = true;
        }
      }

      try {
        await apiGet('/api/test-discriminator-network-error/');
      } catch (err) {
        if (!(err instanceof ApiError) && err instanceof Error) {
          isNetworkError = true;
        }
      }

      expect(isApiError).toBe(true);
      expect(isNetworkError).toBe(true);
    });
  });

  // --------------------------------------------------------------------------
  // Group 5: RequestInit overrides, headers, and 204 handling
  // --------------------------------------------------------------------------
  describe('Group 5: Request overrides & 204 No Content', () => {
    it('enforces HTTP GET even if init specifies method POST', async () => {
      let capturedMethod: string | undefined;
      server.use(
        http.all('/api/test-method-override/', ({ request }) => {
          capturedMethod = request.method;
          return HttpResponse.json({ ok: true });
        }),
      );

      await apiGet('/api/test-method-override/', { method: 'POST' });
      expect(capturedMethod).toBe('GET');
    });

    it('merges custom headers while preserving Accept: application/json', async () => {
      let capturedAccept: string | null = null;
      let capturedCustom: string | null = null;
      server.use(
        http.get('/api/test-headers/', ({ request }) => {
          capturedAccept = request.headers.get('Accept');
          capturedCustom = request.headers.get('X-Custom-Header');
          return HttpResponse.json({ ok: true });
        }),
      );

      await apiGet('/api/test-headers/', {
        headers: { 'X-Custom-Header': 'foobar' },
      });
      expect(capturedAccept).toBe('application/json');
      expect(capturedCustom).toBe('foobar');
    });

    it('handles HTTP 204 No Content gracefully without failing JSON parse', async () => {
      server.use(
        http.get('/api/test-no-content-204/', () => {
          return new HttpResponse(null, { status: 204 });
        }),
      );

      const res = await apiGet('/api/test-no-content-204/');
      expect(res).toEqual({});
    });
  });
});
