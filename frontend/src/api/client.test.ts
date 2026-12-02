import { describe, it, expect } from 'vitest';
import { http, HttpResponse } from 'msw';
import { apiGet, ApiError } from './client';
import { server } from '../test/server';

describe('API Client (apiGet & ApiError)', () => {
  it('TC-002-04: throws ApiError with status 404 and detail "x" on 404 response', async () => {
    server.use(
      http.get('/api/test-not-found/', () => {
        return HttpResponse.json({ detail: 'x' }, { status: 404 });
      }),
    );

    let caughtError: unknown;
    try {
      await apiGet('/api/test-not-found/');
    } catch (error) {
      caughtError = error;
    }

    expect(caughtError).toBeInstanceOf(ApiError);
    const apiError = caughtError as ApiError;
    expect(apiError.status).toBe(404);
    expect(apiError.detail).toBe('x');
  });

  it('parses and returns JSON data on HTTP 200 OK', async () => {
    server.use(
      http.get('/api/test-success/', () => {
        return HttpResponse.json({ success: true, count: 42 }, { status: 200 });
      }),
    );

    const result = await apiGet<{ success: boolean; count: number }>('/api/test-success/');
    expect(result).toEqual({ success: true, count: 42 });
  });

  it('sends credentials mode "same-origin" on all requests', async () => {
    let capturedCredentials: RequestCredentials | undefined;

    server.use(
      http.get('/api/test-credentials/', ({ request }) => {
        capturedCredentials = request.credentials;
        return HttpResponse.json({ ok: true });
      }),
    );

    await apiGet('/api/test-credentials/');
    expect(capturedCredentials).toBe('same-origin');
  });

  it('falls back to status text when error body is not JSON', async () => {
    server.use(
      http.get('/api/test-html-error/', () => {
        return new HttpResponse('<html>Bad Gateway</html>', {
          status: 502,
          statusText: 'Bad Gateway',
          headers: { 'Content-Type': 'text/html' },
        });
      }),
    );

    await expect(apiGet('/api/test-html-error/')).rejects.toThrow(ApiError);
    try {
      await apiGet('/api/test-html-error/');
    } catch (error) {
      const apiError = error as ApiError;
      expect(apiError.status).toBe(502);
      expect(apiError.detail).toContain('Bad Gateway');
    }
  });
});
