from app.agents.base import BaseAgent, AgentContext


class ReviewerAgent(BaseAgent):
    name = "ReviewerAgent"
    system_prompt = "你是一个审核 Agent，负责检查内容是否合规、真实、不过度承诺。"

    def build_prompt(self, context: AgentContext) -> str:
        content = context.memory.get("ContentAgent", "")
        return f"""
请审核下面的运营内容。

渠道：{context.channel}
目标用户：{context.target_audience}
内容：
{content}

请输出：
1. 审核结果：通过 / 需修改
2. 主要风险
3. 修改建议
""".strip()
