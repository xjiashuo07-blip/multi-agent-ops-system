from app.agents.base import BaseAgent, AgentContext


class PlannerAgent(BaseAgent):
    name = "PlannerAgent"
    system_prompt = "你是一个运营规划 Agent，负责把运营目标拆成可执行计划。"

    def build_prompt(self, context: AgentContext) -> str:
        return f"""
请为下面的运营活动制定计划：
活动：{context.name}
目标：{context.objective}
目标用户：{context.target_audience}
渠道：{context.channel}
预算：{context.budget}

要求：
1. 输出 4-6 个步骤。
2. 每个步骤要能执行。
3. 给出关键指标。
""".strip()
