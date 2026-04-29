from dataclasses import dataclass
from app.llm import LLMClient


@dataclass
class AgentContext:
    campaign_id: int
    name: str
    objective: str
    target_audience: str
    channel: str
    budget: float
    tone: str
    memory: dict


class BaseAgent:
    name = "BaseAgent"
    system_prompt = "你是一个通用 Agent。"

    def __init__(self, llm: LLMClient):
        self.llm = llm

    async def run(self, context: AgentContext) -> str:
        prompt = self.build_prompt(context)
        return await self.llm.generate(self.system_prompt, prompt)

    def build_prompt(self, context: AgentContext) -> str:
        return f"""
活动名称：{context.name}
目标：{context.objective}
目标用户：{context.target_audience}
渠道：{context.channel}
预算：{context.budget}
语气：{context.tone}
已有上下文：{context.memory}
请完成你的任务。
""".strip()
