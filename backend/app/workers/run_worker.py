import argparse
import time
from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models import Job, Run, utc_now
from backend.app.db.session import SessionLocal
from backend.app.providers.mock_llm import MockLLMProvider


def process_one(session_factory: Callable[[], Session] = SessionLocal) -> bool:
    with session_factory() as db:
        job = db.scalars(select(Job).where(Job.status == "queued").order_by(Job.created_at)).first()
        if job is None:
            return False
        run = db.get(Run, job.run_id)
        if run is None:
            job.status, job.error, job.finished_at = "failed", "run missing", utc_now()
            db.commit()
            return True
        job.status = run.status = "running"
        job.started_at = utc_now()
        db.commit()

        try:
            provider = MockLLMProvider()
            run.prompt_text = run.task
            run.patch_json = provider.generate_patch(run.task)
            run.status = job.status = "succeeded"
        except Exception as exc:
            run.status = job.status = "failed"
            job.error = f"{type(exc).__name__}: {exc}"
        finally:
            run.finished_at = job.finished_at = utc_now()
            db.commit()
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Process durable research jobs")
    parser.add_argument("--once", action="store_true", help="Process at most one queued job")
    args = parser.parse_args()
    if args.once:
        process_one()
        return
    while True:
        if not process_one():
            time.sleep(1)


if __name__ == "__main__":
    main()
