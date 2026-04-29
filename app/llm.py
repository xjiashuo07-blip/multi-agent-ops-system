import httpx
from app.config import get_settings


class LLMClient:
    """OpenAI 兼容 Chat Completions 客户端。

    没有配置 API Key 时，自动走 mock_generate，方便本地学习和调试。
    """

    def __init__(self):
        self.settings = get_settings()

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        if not self.settings.openai_compatible_api_key:
            return self.mock_generate(system_prompt, user_prompt)

        url = self.settings.openai_compatible_base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.openai_compatible_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.settings.openai_compatible_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
        }
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    def mock_generate(self, system_prompt: str, user_prompt: str) -> str:
        if "运营规划" in system_prompt:
            return """1. 明确目标用户痛点：没计划、难坚持、不会记录训练数据。
2. 制定内容节奏：种草帖、教程帖、对比案例、福利转化。
3. 设计转化路径：评论关键词 -> 私信体验链接 -> 小程序打卡。
4. 指标：曝光、收藏、评论、体验人数、7日留存。"""
        if "数据分析" in system_prompt:
            return """用户洞察：新手更关心简单、可坚持、能看到变化。
运营重点：突出免费体验、训练记录自动化、进步可视化。
风险：不要承诺短期暴瘦或夸张增肌效果。"""
        if "内容创作" in system_prompt:
            return """标题：健身新手别再乱练了，我用这个方法坚持记录了30天
正文：
很多人不是不努力，而是不知道自己到底有没有进步。
我最近用一个健身记录小程序，把每次训练、体重和动作重量都记录下来。
好处是很明显：
1. 不用靠感觉判断有没有进步；
2. 每周能看到自己的训练变化；
3. 更容易坚持，因为数据会给你反馈。
适合刚开始增肌、减脂、想养成训练习惯的人。
评论“记录”，我发你体验方式。"""
        if "审核" in system_prompt:
            return """审核结果：通过。
优化建议：避免绝对化承诺，保留真实体验感。可以加入“因人而异”的提醒。"""
        return "已完成任务。"
