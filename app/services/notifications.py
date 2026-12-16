import json
from app.database import SessionLocal
from app.models import Job, JobStatus, Outbox, Ticket


def send_notification(job_id: int, ticket_id: int):
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        job.attempts += 1
        db.commit()  # persist the attempt count now — immune to a later rollback

        try:
            ticket = db.get(Ticket, ticket_id)
            if ticket is None:
                raise ValueError(f"Ticket {ticket_id} not found")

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

        except Exception as e:
            db.rollback()
            job.status = JobStatus.failed
            job.error = str(e)
            db.commit()
    finally:
        db.close()