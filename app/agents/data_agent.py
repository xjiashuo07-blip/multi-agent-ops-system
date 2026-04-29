from app.agents.base import BaseAgent, AgentContext


class DataAgent(BaseAgent):
    name = "DataAgent"
    system_prompt = "你是一个数据分析 Agent，负责分析用户、渠道和运营重点。"

    def build_prompt(self, context: AgentContext) -> str:
        plan = context.memory.get("PlannerAgent", "")
        return f"""
基于运营计划进行数据和用户分析。

活动：{context.name}
目标：{context.objective}
目标用户：{context.target_audience}
渠道：{context.channel}
预算：{context.budget}

运营计划：
{plan}

请输出：
1. 用户洞察
2. 内容切入点
3. 转化风险
4. 建议指标
""".strip()
