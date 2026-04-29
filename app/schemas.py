from datetime import datetime
from pydantic import BaseModel, Field


class CampaignCreate(BaseModel):
    name: str = Field(..., examples=["健身小程序拉新活动"])
    objective: str = Field(..., examples=["吸引更多健身新手体验微信小程序"])
    target_audience: str = Field(..., examples=["18-30岁想增肌或减脂的新手"])
    channel: str = Field(..., examples=["小红书"])
    budget: float = Field(0, ge=0)
    tone: str = Field("真实、直接、有一点鼓励感")


class CampaignOut(BaseModel):
    id: int
    name: str
    objective: str
    target_audience: str
    channel: str
    budget: float
    tone: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AgentLogOut(BaseModel):
    agent_name: str
    input_text: str
    output_text: str
    created_at: datetime

    model_config = {"from_attributes": True}


class RunOut(BaseModel):
    id: int
    campaign_id: int
    status: str
    summary: str | None
    artifact_path: str | None
    created_at: datetime
    finished_at: datetime | None
    agent_logs: list[AgentLogOut] = []

    model_config = {"from_attributes": True}


class ScheduleRequest(BaseModel):
    campaign_id: int
    cron: str = Field(..., description="APScheduler cron 表达式，例如：hour='9', minute='0'")
    name: str = "daily_ops_job"
