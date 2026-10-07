const BASE = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export type Job = { id: string; run_id: string; status: string; error: string | null };
export type Run = { id: string; task: string; retrieval_mode: string; model_id: string; status: string; patch: { files: { path: string; content: string }[] } | null };
export type Submitted = { run_id: string; job_id: string; status: string };

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE}${path}`, init);
  if (!response.ok) throw new Error(`${response.status}: ${await response.text()}`);
  return response.json() as Promise<T>;
}

export const submitTask = (task: string) => request<Submitted>("/api/v1/runs", {
  method: "POST", headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ task, retrieval_mode: "B0" }),
});
export const getJob = (id: string) => request<Job>(`/api/v1/jobs/${id}`);
export const getRun = (id: string) => request<Run>(`/api/v1/runs/${id}`);
