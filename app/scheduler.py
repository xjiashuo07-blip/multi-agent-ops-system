import asyncio
from apscheduler.schedulers.background import BackgroundScheduler
from app.db import SessionLocal
from app.orchestrator import Orchestrator

scheduler = BackgroundScheduler()


def start_scheduler():
    if not scheduler.running:
        scheduler.start()


def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown()


def run_campaign_job(campaign_id: int):
    db = SessionLocal()
    try:
        orchestrator = Orchestrator(db)
        asyncio.run(orchestrator.run_campaign(campaign_id))
    finally:
        db.close()


def add_daily_job(job_id: str, campaign_id: int, hour: int = 9, minute: int = 0):
    scheduler.add_job(
        run_campaign_job,
        trigger="cron",
        id=job_id,
        replace_existing=True,
        hour=hour,
        minute=minute,
        args=[campaign_id],
    )
