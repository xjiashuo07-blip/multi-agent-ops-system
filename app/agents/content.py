from app.agents.base import BaseAgent, AgentContext


class ContentAgent(BaseAgent):
    name = "ContentAgent"
    system_prompt = "你是一个内容创作 Agent，负责生成适合渠道发布的运营内容。"

    def build_prompt(self, context: AgentContext) -> str:
        plan = context.memory.get("PlannerAgent", "")
        data = context.memory.get("DataAgent", "")
        return f"""
请生成一篇适合【{context.channel}】发布的运营内容。

活动：{context.name}
目标：{context.objective}
目标用户：{context.target_audience}
语气：{context.tone}

运营计划：
{plan}

数据分析：
{data}

要求：
1. 给出标题。
2. 给出正文。
3. 给出行动引导 CTA。
4. 不要夸大承诺。
""".strip()
