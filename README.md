# 多 Agent 协同运营自动化系统 MVP

这是一个可直接运行的 Python 项目，适合学习和二次开发。

## 功能

- 运营活动 Campaign 创建
- PlannerAgent：拆解运营任务
- DataAgent：分析目标用户与运营重点
- ContentAgent：生成运营内容
- ReviewerAgent：审核内容风险与质量
- ExecutorAgent：执行/落盘产物
- Orchestrator：统一编排多个 Agent
- Scheduler：支持定时运行
- FastAPI：提供接口
- SQLite：保存活动、运行记录和 Agent 输出
- 支持 OpenAI 兼容 API；无 Key 时自动 Mock

## 快速启动

```bash
cd multi_agent_ops_system
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux

uvicorn app.main:app --reload
```

打开：

- API 文档：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

## 测试流程

1. POST `/campaigns` 创建活动。
2. POST `/campaigns/{campaign_id}/run` 执行多 Agent 流程。
3. GET `/campaigns/{campaign_id}/runs` 查看运行结果。

示例请求体：

```json
{
  "name": "健身小程序拉新活动",
  "objective": "吸引更多健身新手体验微信小程序",
  "target_audience": "18-30岁想增肌或减脂的新手",
  "channel": "小红书",
  "budget": 300,
  "tone": "真实、直接、有一点鼓励感"
}
```

## 使用真实大模型

把 `.env` 里的配置改成你的 OpenAI 兼容中转站：

```env
OPENAI_COMPATIBLE_API_KEY=你的key
OPENAI_COMPATIBLE_BASE_URL=https://你的中转站/v1
OPENAI_COMPATIBLE_MODEL=你的模型名
```

如果你用的是 Codex/Claude Code 中转站，只要它兼容 OpenAI Chat Completions 格式，一般也能用。

## 项目结构

```text
multi_agent_ops_system/
  app/
    main.py
    config.py
    db.py
    models.py
    schemas.py
    llm.py
    orchestrator.py
    scheduler.py
    agents/
      base.py
      planner.py
      data_agent.py
      content.py
      reviewer.py
      executor.py
  artifacts/
  requirements.txt
  .env.example
  README.md
```
