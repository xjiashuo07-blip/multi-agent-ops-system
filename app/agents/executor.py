from pathlib import Path
from datetime import datetime
from app.config import get_settings
from app.agents.base import AgentContext


class ExecutorAgent:
    name = "ExecutorAgent"

    def __init__(self):
        settings = get_settings()
        self.artifact_dir = Path(settings.artifact_dir)
        self.artifact_dir.mkdir(parents=True, exist_ok=True)

    async def run(self, context: AgentContext) -> str:
        filename = f"campaign_{context.campaign_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.md"
        path = self.artifact_dir / filename

        content = f"""# {context.name}

## 目标
{context.objective}

## 目标用户
{context.target_audience}

## 渠道
{context.channel}

## 预算
{context.budget}

## PlannerAgent 输出
{context.memory.get('PlannerAgent', '')}

## DataAgent 输出
{context.memory.get('DataAgent', '')}

## ContentAgent 输出
{context.memory.get('ContentAgent', '')}

## ReviewerAgent 输出
{context.memory.get('ReviewerAgent', '')}
"""
        path.write_text(content, encoding="utf-8")
        return str(path)
