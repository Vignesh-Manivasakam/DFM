import { describe, it, expect } from 'vitest';
import { screen } from '@testing-library/react';
import { delay, http, HttpResponse } from 'msw';
import { App } from './App';
import { server } from './test/server';
import { renderWithProviders } from './test/utils';
import { APP_TITLE } from './features/home/strings';

describe('App component (TC-002)', () => {
  it('TC-002-03 shows checking state on initial render', () => {
    server.use(
      http.get('/api/health/', async () => {
        await delay('infinite');
        return HttpResponse.json({ status: 'ok', db: true });
      }),
    );

    renderWithProviders(<App />);
    expect(screen.getByText('Checking API…')).toBeInTheDocument();
    expect(screen.getByText(APP_TITLE)).toBeInTheDocument();
  });

  it('TC-002-01 shows "API: ok" when health check succeeds', async () => {
    renderWithProviders(<App />);
    expect(screen.getByText(APP_TITLE)).toBeInTheDocument();
    const statusElement = await screen.findByText('API: ok');
    expect(statusElement).toBeInTheDocument();
  });

  it('TC-002-02 shows "API: unavailable" when health check returns 503', async () => {
    server.use(
      http.get('/api/health/', () => {
        return HttpResponse.json({ status: 'error', db: false }, { status: 503 });
      }),
    );
    renderWithProviders(<App />);
    const statusElement = await screen.findByText('API: unavailable');
    expect(statusElement).toBeInTheDocument();
  });
});
