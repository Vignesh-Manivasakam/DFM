/**
 * Custom error class for API request failures.
 */
export class ApiError extends Error {
  readonly status: number;
  readonly detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.name = 'ApiError';
    this.status = status;
    this.detail = detail;

    // Restore prototype chain for accurate instanceof checks
    Object.setPrototypeOf(this, ApiError.prototype);
  }
}

/**
 * Generic GET helper using native fetch with same-origin credentials.
 * Throws ApiError on non-2xx responses.
 *
 * @template T - Expected JSON response shape
 * @param path - URL or path to request
 * @param init - Optional RequestInit overrides (e.g. AbortSignal)
 */
export async function apiGet<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    credentials: 'same-origin',
    ...init,
    method: 'GET',
    headers: {
      Accept: 'application/json',
      ...init?.headers,
    },
  });

  if (!response.ok) {
    let detail = response.statusText || `HTTP error ${response.status}`;
    try {
      const data = await response.json();
      if (data && typeof data === 'object' && typeof data.detail === 'string') {
        detail = data.detail;
      } else if (typeof data === 'string') {
        detail = data;
      }
    } catch {
      // Non-JSON or empty response body; fallback remains active
    }
    throw new ApiError(response.status, detail);
  }

  // Gracefully handle 204 No Content
  if (response.status === 204) {
    return {} as T;
  }

  return (await response.json()) as T;
}
