import { useEffect, useState } from "react";
import { getJob, getRun, submitTask, type Run } from "./api/client";

export default function App() {
  const [task, setTask] = useState("Add a health-check endpoint to the repository");
  const [jobId, setJobId] = useState<string | null>(null);
  const [runId, setRunId] = useState<string | null>(null);
  const [status, setStatus] = useState("idle");
  const [result, setResult] = useState<Run | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!jobId || !runId || ["succeeded", "failed"].includes(status)) return;
    const timer = window.setInterval(async () => {
      try {
        const job = await getJob(jobId);
        setStatus(job.status);
        if (job.status === "failed") setError(job.error ?? "The job failed");
        if (job.status === "succeeded") setResult(await getRun(runId));
      } catch (cause) {
        setError(cause instanceof Error ? cause.message : "Unable to load job");
      }
    }, 1000);
    return () => window.clearInterval(timer);
  }, [jobId, runId, status]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null); setResult(null); setStatus("submitting");
    try {
      const created = await submitTask(task);
      setJobId(created.job_id); setRunId(created.run_id); setStatus(created.status);
    } catch (cause) {
      setStatus("failed");
      setError(cause instanceof Error ? cause.message : "Submission failed");
    }
  }

  return <main>
    <p className="eyebrow">Research prototype · Phase 0</p>
    <h1>AST-aware repository code generation</h1>
    <p>This first slice verifies durable task submission and a deterministic mock patch. Retrieval and code execution are added in later phases.</p>
    <form onSubmit={submit}>
      <label htmlFor="task">Repository task</label>
      <textarea id="task" value={task} onChange={event => setTask(event.target.value)} rows={5} minLength={3} required />
      <div className="controls"><span>Mode: B0 mock</span><button disabled={status === "submitting" || status === "running" || status === "queued"}>Generate mock patch</button></div>
    </form>
    <section aria-live="polite"><h2>Run status</h2><p>{status}</p>{error && <p className="error">{error}</p>}{runId && <small>Run ID: {runId}</small>}</section>
    {result?.patch && <section><h2>Generated files</h2>{result.patch.files.map(file => <article key={file.path}><h3>{file.path}</h3><pre>{file.content}</pre></article>)}</section>}
  </main>;
}
