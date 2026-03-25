"""
Notion 选题库推送脚本
用法：python notion_push.py
"""

import os
import ssl
import urllib.request
import urllib.error
import json
from datetime import datetime

_SSL_CTX = ssl._create_unverified_context()

NOTION_TOKEN = os.environ.get("NOTION_TOKEN", "")
DATABASE_ID = os.environ.get("NOTION_DATABASE_ID", "")

if not NOTION_TOKEN or not DATABASE_ID:
    raise RuntimeError("请先设置环境变量 NOTION_TOKEN 和 NOTION_DATABASE_ID，参考 .env.example")

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}


def _text_block(content: str) -> dict:
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": content}}]}}

def _heading_block(content: str) -> dict:
    return {"object": "block", "type": "heading_2", "heading_2": {"rich_text": [{"type": "text", "text": {"content": content}}]}}

def _divider() -> dict:
    return {"object": "block", "type": "divider", "divider": {}}

def _write_body(page_id: str, body: str):
    """把正文字符串按段落写入页面 body，每段不超过 2000 字"""
    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
    blocks = []
    for p in paragraphs:
        # Notion 单个 block 上限 2000 字
        for chunk in [p[i:i+2000] for i in range(0, len(p), 2000)]:
            blocks.append(_text_block(chunk))

    # Notion API 单次最多 100 个 block
    for i in range(0, len(blocks), 100):
        payload = json.dumps({"children": blocks[i:i+100]}).encode("utf-8")
        req = urllib.request.Request(
            f"https://api.notion.com/v1/blocks/{page_id}/children",
            data=payload,
            headers=HEADERS,
            method="PATCH",
        )
        with urllib.request.urlopen(req, context=_SSL_CTX) as resp:
            resp.read()


def push_topic(
    title: str,
    platform: str,            # "小红书" | "公众号" | "两者"
    content_type: str,         # "干货" | "故事" | "热点" | "观点"
    priority: str,             # "高" | "中" | "低"
    agent: str,                # "小红书Agent" | "公众号Agent" | "两者" | "应届生职场科普官"
    score: float,              # 综合评分，如 4.3
    core_angle: str,           # 核心角度
    publish_date: str = None,  # 建议发布时间，格式 "2026-03-25"，可不填
    summary: str = "",         # 内容摘要，可不填
    body: str = "",            # 完整正文（标题备选+正文+标签+封面文案），写入页面 body
):
    properties = {
        "选题标题": {"title": [{"text": {"content": title}}]},
        "平台": {"select": {"name": platform}},
        "内容类型": {"select": {"name": content_type}},
        "优先级": {"select": {"name": priority}},
        "状态": {"select": {"name": "待派发"}},
        "负责Agent": {"select": {"name": agent}},
        "综合评分": {"number": score},
        "核心角度": {"rich_text": [{"text": {"content": core_angle}}]},
    }

    if publish_date:
        properties["建议发布时间"] = {"date": {"start": publish_date}}

    if summary:
        properties["内容摘要"] = {"rich_text": [{"text": {"content": summary}}]}

    payload = json.dumps({
        "parent": {"database_id": DATABASE_ID},
        "properties": properties,
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.notion.com/v1/pages",
        data=payload,
        headers=HEADERS,
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, context=_SSL_CTX) as resp:
            result = json.loads(resp.read())
            page_id = result["id"]
            if body:
                _write_body(page_id, body)
            print(f"✅ 已写入：{title}")
            return result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print(f"❌ 写入失败：{title}\n   错误：{error_body}")
        return None


# ── 示例：直接修改下面的数据，运行脚本即可批量写入 ──────────────────

TOPICS = [
    {
        "title": "简历投了100封没人回？你可能踩了这5个雷",
        "platform": "小红书",
        "content_type": "干货",
        "priority": "高",
        "agent": "小红书Agent",
        "score": 4.3,
        "core_angle": "把求职者最常见的简历硬伤具象化，直接给可操作的修改方法",
        "publish_date": "2026-03-25",
    },
    {
        "title": "我考研上岸了，但我后悔了",
        "platform": "公众号",
        "content_type": "故事",
        "priority": "高",
        "agent": "公众号Agent",
        "score": 4.3,
        "core_angle": "上岸后发现研究生生活与预期落差极大，引发对「考研=出路」这一预设的反思",
        "publish_date": "2026-03-25",
    },
    {
        "title": "试用期最后一个月，我做了这3件事顺利转正",
        "platform": "小红书",
        "content_type": "干货",
        "priority": "高",
        "agent": "应届生职场科普官",
        "score": 4.3,
        "core_angle": "试用期转正不靠运气，靠在关键时间节点做对3件具体的事",
        "publish_date": "2026-03-25",
    },
    {
        "title": "金三银四，我身边跳槽的人都怎么样了",
        "platform": "两者",
        "content_type": "观点",
        "priority": "高",
        "agent": "两者",
        "score": 4.0,
        "core_angle": "不劝跳不劝留，用3个真实案例呈现不同选择的真实代价",
        "publish_date": "2026-03-28",
    },
    {
        "title": "面试官说「我们再联系你」，其实是什么意思",
        "platform": "小红书",
        "content_type": "干货",
        "priority": "中",
        "agent": "小红书Agent",
        "score": 3.7,
        "core_angle": "破解面试黑话，给应届生一个读懂信号的工具",
        "publish_date": "2026-04-01",
    },
    {
        "title": "35岁，我被优化了",
        "platform": "公众号",
        "content_type": "故事",
        "priority": "中",
        "agent": "公众号Agent",
        "score": 3.7,
        "core_angle": "不渲染悲情，写一个人在被裁后重新找到坐标的过程",
        "publish_date": "2026-04-05",
    },
    {
        "title": "大四下学期还能做什么？学长学姐告诉你",
        "platform": "两者",
        "content_type": "干货",
        "priority": "中",
        "agent": "两者",
        "score": 3.3,
        "core_angle": "卡着春招节点，给还没着落的大四生一个具体行动清单",
        "publish_date": "2026-03-28",
    },
]


if __name__ == "__main__":
    print(f"开始写入 {len(TOPICS)} 条选题...\n")
    for topic in TOPICS:
        push_topic(**topic)
    print("\n全部完成。")
