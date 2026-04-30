import type { EC2Instance, S3Bucket, CISResult, ScanMeta, ScanSummary } from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || `Request failed: ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  triggerScan: (): Promise<ScanSummary> =>
    apiFetch("/api/v1/scan", { method: "POST" }),

  listScans: (): Promise<ScanMeta[]> =>
    apiFetch("/api/v1/scans"),

  getInstances: (scanId?: string): Promise<EC2Instance[]> =>
    apiFetch(`/api/v1/instances${scanId ? `?scan_id=${scanId}` : ""}`),

  getBuckets: (scanId?: string): Promise<S3Bucket[]> =>
    apiFetch(`/api/v1/buckets${scanId ? `?scan_id=${scanId}` : ""}`),

  getCisResults: (scanId?: string): Promise<CISResult[]> =>
    apiFetch(`/api/v1/cis-results${scanId ? `?scan_id=${scanId}` : ""}`),
};
