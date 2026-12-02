import { http, HttpResponse } from 'msw';

export const handlers = [
  http.get('/api/health/', () => {
    return HttpResponse.json({ status: 'ok', db: true }, { status: 200 });
  }),
];
