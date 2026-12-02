import { describe, it, expect, vi } from 'vitest';
import { screen, waitFor, act } from '@testing-library/react';
import { delay, http, HttpResponse } from 'msw';
import { App } from './App';
import { server } from './test/server';
import { renderWithProviders } from './test/utils';
import { APP_TITLE, STATUS_CHECKING, STATUS_OK, STATUS_UNAVAILABLE } from './features/home/strings';

describe('App Reactive UI States & Stress Verification (Empirical Challenger)', () => {
  // --------------------------------------------------------------------------
  // 1. Initial Render Verification
  // --------------------------------------------------------------------------
  describe('Initial Render Immediate State', () => {
    it('immediately displays "Checking API…" on initial synchronous render with Loader and App Title', () => {
      // Delay infinitely so we capture pure initial synchronous state
      server.use(
        http.get('/api/health/', async () => {
          await delay('infinite');
          return HttpResponse.json({ status: 'ok', db: true });
        }),
      );

      const { container, unmount } = renderWithProviders(<App />);

      // Verify DOM synchronously immediately after render
      const statusElem = screen.getByTestId('api-health-status');
      expect(statusElem).toHaveTextContent(STATUS_CHECKING);
      expect(screen.getByText(APP_TITLE)).toBeInTheDocument();

      // Mantine Loader should be in the DOM
      const loader = container.querySelector('.mantine-Loader-root');
      expect(loader).toBeInTheDocument();

      // Ensure neither target state is rendered
      expect(screen.queryByText(STATUS_OK)).not.toBeInTheDocument();
      expect(screen.queryByText(STATUS_UNAVAILABLE)).not.toBeInTheDocument();

      unmount();
    });
  });

  // --------------------------------------------------------------------------
  // 2. Delayed Response & Anti-Flicker Verification
  // --------------------------------------------------------------------------
  describe('Delayed Responses and Anti-Flickering', () => {
    it('remains continuously in "Checking API…" state during delayed responses without flickering', async () => {
      let resolveBackend: () => void = () => {};
      const pendingGate = new Promise<void>((resolve) => {
        resolveBackend = resolve;
      });

      server.use(
        http.get('/api/health/', async () => {
          await pendingGate;
          return HttpResponse.json({ status: 'ok', db: true });
        }),
      );

      const { container, rerender } = renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      // T = 0ms: initial render
      expect(statusElem).toHaveTextContent(STATUS_CHECKING);
      expect(container.querySelector('.mantine-Loader-root')).toBeInTheDocument();
      expect(screen.queryByText(STATUS_OK)).toBeNull();
      expect(screen.queryByText(STATUS_UNAVAILABLE)).toBeNull();

      // Simulate re-renders during the flight of the HTTP request
      rerender(<App />);
      expect(statusElem).toHaveTextContent(STATUS_CHECKING);
      expect(container.querySelector('.mantine-Loader-root')).toBeInTheDocument();
      expect(screen.queryByText(STATUS_OK)).toBeNull();
      expect(screen.queryByText(STATUS_UNAVAILABLE)).toBeNull();

      rerender(<App />);
      expect(statusElem).toHaveTextContent(STATUS_CHECKING);

      // Now release the backend response
      await act(async () => {
        resolveBackend();
      });

      // Assert transition to "API: ok"
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_OK);
      });

      // Loader should no longer be present
      expect(container.querySelector('.mantine-Loader-root')).not.toBeInTheDocument();
      expect(screen.queryByText(STATUS_CHECKING)).not.toBeInTheDocument();
      expect(screen.queryByText(STATUS_UNAVAILABLE)).not.toBeInTheDocument();
    });

    it('gracefully handles component unmounting while health check request is still pending', async () => {
      const consoleErrorSpy = vi.spyOn(console, 'error').mockImplementation(() => {});

      server.use(
        http.get('/api/health/', async () => {
          await delay(200);
          return HttpResponse.json({ status: 'ok', db: true });
        }),
      );

      const { unmount } = renderWithProviders(<App />);
      expect(screen.getByTestId('api-health-status')).toHaveTextContent(STATUS_CHECKING);

      // Unmount before response arrives
      unmount();

      // Wait for delay to expire
      await new Promise((r) => setTimeout(r, 250));

      // Confirm no unhandled React state update errors on unmounted component
      expect(consoleErrorSpy).not.toHaveBeenCalled();
      consoleErrorSpy.mockRestore();
    });
  });

  // --------------------------------------------------------------------------
  // 3. Simulated Network Disconnections & Error Variations
  // --------------------------------------------------------------------------
  describe('Simulated Network Disconnections and Error Handling', () => {
    it('transitions to "API: unavailable" on network-level disconnection (connection reset / dropped)', async () => {
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.error();
        }),
      );

      const { container } = renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      // Starts in checking
      expect(statusElem).toHaveTextContent(STATUS_CHECKING);

      // Transitions to unavailable
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });

      expect(container.querySelector('.mantine-Loader-root')).not.toBeInTheDocument();
      expect(screen.queryByText(STATUS_OK)).not.toBeInTheDocument();
    });

    it('transitions to "API: unavailable" on HTTP 503 Service Unavailable', async () => {
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.json({ status: 'error', db: false }, { status: 503 });
        }),
      );

      renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });
    });

    it('transitions to "API: unavailable" on HTTP 502 Bad Gateway with HTML body', async () => {
      server.use(
        http.get('/api/health/', () => {
          return new HttpResponse('<html><body>502 Bad Gateway</body></html>', {
            status: 502,
            headers: { 'Content-Type': 'text/html' },
          });
        }),
      );

      renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });
    });

    it('transitions to "API: unavailable" on HTTP 500 Internal Server Error with empty body', async () => {
      server.use(
        http.get('/api/health/', () => {
          return new HttpResponse(null, { status: 500 });
        }),
      );

      renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });
    });

    it('transitions to "API: unavailable" when payload status is "down" or "degraded"', async () => {
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.json({ status: 'degraded', db: false }, { status: 200 });
        }),
      );

      renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });
    });

    it('transitions to "API: unavailable" when payload is empty JSON object', async () => {
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.json({}, { status: 200 });
        }),
      );

      renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });
    });
  });

  // --------------------------------------------------------------------------
  // 4. Recovery Transitions (Unavailable -> Ok and Multi-cycle recovery)
  // --------------------------------------------------------------------------
  describe('Subsequent Recovery Transitions', () => {
    it('reliably transitions from "API: unavailable" to "API: ok" after network recovers', async () => {
      // 1. Backend starts disconnected
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.error();
        }),
      );

      const { queryClient, container } = renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });
      expect(container.querySelector('.mantine-Loader-root')).not.toBeInTheDocument();

      // 2. Backend service restored
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.json({ status: 'ok', db: true });
        }),
      );

      // 3. Trigger refetch / recovery
      await act(async () => {
        await queryClient.refetchQueries({ queryKey: ['health'] });
      });

      // 4. Verify transition to "API: ok"
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_OK);
      });
      expect(screen.queryByText(STATUS_UNAVAILABLE)).not.toBeInTheDocument();
      expect(screen.queryByText(STATUS_CHECKING)).not.toBeInTheDocument();
    });

    it('endures multiple successive outage and recovery cycles (ok -> unavailable -> ok -> unavailable -> ok)', async () => {
      // Cycle 0: starts ok
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.json({ status: 'ok', db: true });
        }),
      );

      const { queryClient } = renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_OK);
      });

      // Cycle 1: Outage (503)
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.json({ status: 'error', db: false }, { status: 503 });
        }),
      );
      await act(async () => {
        await queryClient.refetchQueries({ queryKey: ['health'] });
      });
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });

      // Cycle 2: Recovery (200 ok)
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.json({ status: 'ok', db: true });
        }),
      );
      await act(async () => {
        await queryClient.refetchQueries({ queryKey: ['health'] });
      });
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_OK);
      });

      // Cycle 3: Hard network drop (HttpResponse.error)
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.error();
        }),
      );
      await act(async () => {
        await queryClient.refetchQueries({ queryKey: ['health'] });
      });
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });

      // Cycle 4: Final recovery (200 ok)
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.json({ status: 'ok', db: true });
        }),
      );
      await act(async () => {
        await queryClient.refetchQueries({ queryKey: ['health'] });
      });
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_OK);
      });
    });

    it('re-enters "Checking API…" if query cache is reset upon reconnection attempt', async () => {
      // Start in unavailable state
      server.use(
        http.get('/api/health/', () => {
          return HttpResponse.error();
        }),
      );

      const { queryClient, container } = renderWithProviders(<App />);
      const statusElem = screen.getByTestId('api-health-status');

      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_UNAVAILABLE);
      });

      // Setup delayed recovery response
      let resolveRecovery: () => void = () => {};
      const recoveryGate = new Promise<void>((resolve) => {
        resolveRecovery = resolve;
      });

      server.use(
        http.get('/api/health/', async () => {
          await recoveryGate;
          return HttpResponse.json({ status: 'ok', db: true });
        }),
      );

      // Reset queries clears cache and sets status back to pending
      act(() => {
        queryClient.resetQueries({ queryKey: ['health'] });
      });

      // State is back to "Checking API…" with Loader
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_CHECKING);
      });
      expect(container.querySelector('.mantine-Loader-root')).toBeInTheDocument();

      // Resolve recovery
      await act(async () => {
        resolveRecovery();
      });

      // Reaches "API: ok"
      await waitFor(() => {
        expect(statusElem).toHaveTextContent(STATUS_OK);
      });
    });
  });
});
