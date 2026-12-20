# tests/test_jobs.py

import pytest

import app.services.notifications as notifications_module
from app.models import Job, JobStatus


@pytest.mark.asyncio
async def test_send_notification_marks_job_failed_on_bad_ticket(db_session, test_user):
    job = Job(
        type="send_notification",
        payload='{"ticket_id": 99999}',
        user_id=test_user["id"],
    )
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    fake_ctx = {"job_try": 3}  # >= MAX_TRIES, so it takes the "mark failed" branch, not Retry
    await notifications_module.send_notification(fake_ctx, job_id=job.id, ticket_id=99999)

    db_session.refresh(job)
    assert job.status == JobStatus.failed
    assert job.error is not None
    assert "99999" in job.error
    assert job.attempts == 1