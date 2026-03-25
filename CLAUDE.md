# 职场成长内容生产系统

这是一个 Multi-Agent 内容生产系统，专注于**职场/成长**赛道，覆盖小红书和微信公众号两个平台。

---

## 系统架构

```
你（用户）
    ↓ 给方向 / 说「热点选题」

[选题策划专家] ← Orchestrator 总指挥
agents/topic-planner.md
    ├── 生成选题清单
    ├── 打标签分类（平台/优先级/类型）
    ├── 存入 Notion 选题库
    └── 派发任务给对应 Agent
         ↓                    ↓
[小红书Agent]          [公众号Agent]
agents/xiaohongshu-agent.md   agents/wechat-agent.md
    ↓                              ↓
  生成内容                       生成内容
    └──────────┬────────────────┘
               ↓
    结果写回 Notion 选题库
```

---

## 文件说明

```
xiaohongshu-agent-system/
│
├── CLAUDE.md                    ← 你现在看的这个文件，系统总说明
│
├── agents/                      ← 所有 Agent 的 System Prompt
│   ├── topic-planner.md         ← 选题策划专家（Orchestrator）
│   ├── xiaohongshu-agent.md     ← 小红书爆文内容官（Worker）
│   └── wechat-agent.md          ← 公众号爆文内容官（Worker）
│
└── skills/                      ← 公共 Skill（所有 Agent 共用）
    └── shared-skill.md          ← 选题热点判断 + 标题公式库
```

---

## 使用方式

### 在 Claude Chat（VSCode）中使用

每次对话时，根据你要执行的任务，在对话开头声明当前角色：

**启动选题策划专家：**
```
请读取 agents/topic-planner.md，按照其中的角色和流程工作。

模式：热点选题
```

**启动小红书Agent：**
```
请读取 agents/xiaohongshu-agent.md 和 skills/shared-skill.md，按照其中的角色和流程工作。

选题方向：xxx
核心素材：xxx
```

**启动公众号Agent：**
```
请读取 agents/wechat-agent.md 和 skills/shared-skill.md，按照其中的角色和流程工作。

选题方向：xxx
核心素材：xxx
```

**完整流水线（推荐）：**
```
请读取以下文件并按系统流程工作：
- agents/topic-planner.md（主导）
- agents/xiaohongshu-agent.md
- agents/wechat-agent.md
- skills/shared-skill.md

模式：批量生成
方向关键词：xxx
```

---

## Notion 选题库

数据库已建立，包含以下字段：
- 选题标题、平台、内容类型、优先级
- 状态（待派发 → 已派发 → 内容已生成 → 已发布）
- 负责Agent、综合评分、核心角度、建议发布时间、内容摘要

三个视图：
- 🗂 流水线看板（按状态分组）
- 📊 优先级排期表
- 📅 发布日历

---

## 工作流 SOP

1. 打开 `topic-planner` 对话 → 生成本周选题清单 → 存入 Notion
2. 从 Notion 选高优先级选题 → 复制派发指令
3. 打开对应 Agent 对话 → 粘贴派发指令 → 获取完整内容
4. 审核内容 → 手动发布
5. 发布后把数据反馈给 Agent → 获取复盘建议
