import { useQuery, type UseQueryResult } from '@tanstack/react-query';
import { apiGet, ApiError } from './client';

export interface HealthResponse {
  status: string;
  db: boolean;
}

/**
 * React hook querying the backend health endpoint (/api/health/).
 */
export function useHealth(): UseQueryResult<HealthResponse, ApiError | Error> {
  return useQuery<HealthResponse, ApiError | Error>({
    queryKey: ['health'],
    queryFn: () => apiGet<HealthResponse>('/api/health/'),
  });
}
