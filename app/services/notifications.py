import asyncio

from arq.worker import Retry

from app.database import SessionLocal
from app.models import Job, JobStatus, Outbox, Ticket

MAX_TRIES = 3

async def send_notification(ctx, job_id: int, ticket_id: int):
    try:
        await asyncio.to_thread(_send_notification_sync, job_id, ticket_id)
    except Exception as e:
        if ctx['job_try']>=MAX_TRIES:
            await asyncio.to_thread(_mark_job_failed,job_id,str(e))
            return
        raise Retry(defer=2**ctx['job_try'])


def _send_notification_sync(job_id: int, ticket_id: int):
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        job.attempts += 1
        db.commit()

        try:
            ticket = db.get(Ticket, ticket_id)
            if ticket is None:
                raise ValueError(f"Ticket {ticket_id} not found")

            existing = db.query(Outbox).filter_by(ticket_id=ticket.id).first()
            if existing is None:
                outbox_entry = Outbox(
                    ticket_id=ticket.id,
                    recipient=ticket.owner.email,
                    subject=f"Ticket #{ticket.id} created",
                    body=f"Your ticket '{ticket.title}' has been received and is being processed.",
                )
                db.add(outbox_entry)

            job.status = JobStatus.done
            job.error = None
            db.commit()

        except Exception:
            db.rollback()
            raise
    finally:
        db.close()

def _mark_job_failed(job_id:int,error_text:str):
    db = SessionLocal()
    try:
        job = db.get(Job,job_id)
        job.status=JobStatus.failed
        job.error=error_text
        db.commit()
    finally:
        db.close()