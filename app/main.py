from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from app import models, schemas
from app.config import get_settings
from app.db import get_db, init_db
from app.orchestrator import Orchestrator
from app.scheduler import add_daily_job, shutdown_scheduler, start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    start_scheduler()
    yield
    shutdown_scheduler()


settings = get_settings()
app = FastAPI(title=settings.app_name, lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}


@app.post("/campaigns", response_model=schemas.CampaignOut)
def create_campaign(payload: schemas.CampaignCreate, db: Session = Depends(get_db)):
    campaign = models.Campaign(**payload.model_dump())
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign


@app.get("/campaigns", response_model=list[schemas.CampaignOut])
def list_campaigns(db: Session = Depends(get_db)):
    return db.scalars(select(models.Campaign).order_by(models.Campaign.id.desc())).all()


@app.get("/campaigns/{campaign_id}", response_model=schemas.CampaignOut)
def get_campaign(campaign_id: int, db: Session = Depends(get_db)):
    campaign = db.get(models.Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@app.post("/campaigns/{campaign_id}/run", response_model=schemas.RunOut)
async def run_campaign(campaign_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Campaign, campaign_id):
        raise HTTPException(status_code=404, detail="Campaign not found")
    orchestrator = Orchestrator(db)
    try:
        run = await orchestrator.run_campaign(campaign_id)
        return db.scalar(
            select(models.Run)
            .where(models.Run.id == run.id)
            .options(selectinload(models.Run.agent_logs))
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/campaigns/{campaign_id}/runs", response_model=list[schemas.RunOut])
def list_runs(campaign_id: int, db: Session = Depends(get_db)):
    return db.scalars(
        select(models.Run)
        .where(models.Run.campaign_id == campaign_id)
        .options(selectinload(models.Run.agent_logs))
        .order_by(models.Run.id.desc())
    ).all()


@app.post("/campaigns/{campaign_id}/schedule-daily")
def schedule_daily(campaign_id: int, hour: int = 9, minute: int = 0, db: Session = Depends(get_db)):
    if not db.get(models.Campaign, campaign_id):
        raise HTTPException(status_code=404, detail="Campaign not found")
    job_id = f"campaign_{campaign_id}_daily"
    add_daily_job(job_id=job_id, campaign_id=campaign_id, hour=hour, minute=minute)
    return {"message": "scheduled", "job_id": job_id, "hour": hour, "minute": minute}
