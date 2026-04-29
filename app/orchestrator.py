from datetime import datetime
from sqlalchemy.orm import Session
from app import models
from app.agents.base import AgentContext
from app.agents.planner import PlannerAgent
from app.agents.data_agent import DataAgent
from app.agents.content import ContentAgent
from app.agents.reviewer import ReviewerAgent
from app.agents.executor import ExecutorAgent
from app.llm import LLMClient


class Orchestrator:
    def __init__(self, db: Session):
        self.db = db
        self.llm = LLMClient()
        self.agents = [
            PlannerAgent(self.llm),
            DataAgent(self.llm),
            ContentAgent(self.llm),
            ReviewerAgent(self.llm),
        ]
        self.executor = ExecutorAgent()

    async def run_campaign(self, campaign_id: int) -> models.Run:
        campaign = self.db.get(models.Campaign, campaign_id)
        if not campaign:
            raise ValueError("Campaign not found")

        run = models.Run(campaign_id=campaign.id, status="running")
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)

        memory: dict[str, str] = {}
        context = AgentContext(
            campaign_id=campaign.id,
            name=campaign.name,
            objective=campaign.objective,
            target_audience=campaign.target_audience,
            channel=campaign.channel,
            budget=campaign.budget,
            tone=campaign.tone,
            memory=memory,
        )

        try:
            for agent in self.agents:
                input_snapshot = str(context.memory)
                output = await agent.run(context)
                memory[agent.name] = output

                self.db.add(models.AgentLog(
                    run_id=run.id,
                    agent_name=agent.name,
                    input_text=input_snapshot,
                    output_text=output,
                ))
                self.db.commit()

            artifact_path = await self.executor.run(context)
            self.db.add(models.AgentLog(
                run_id=run.id,
                agent_name=self.executor.name,
                input_text=str(context.memory),
                output_text=artifact_path,
            ))

            run.status = "success"
            run.summary = self._build_summary(memory)
            run.artifact_path = artifact_path
            run.finished_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(run)
            return run

        except Exception as exc:
            run.status = "failed"
            run.summary = f"运行失败：{exc}"
            run.finished_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(run)
            raise

    def _build_summary(self, memory: dict[str, str]) -> str:
        return "\n\n".join([
            "多 Agent 运营流程已完成。",
            "【计划】\n" + memory.get("PlannerAgent", ""),
            "【内容】\n" + memory.get("ContentAgent", ""),
            "【审核】\n" + memory.get("ReviewerAgent", ""),
        ])
