"""
Batch-generate articles with OpenAI-compatible API.
Usage: python generate.py --category subscription_guides [--count 3] [--dry-run]
"""

import argparse
import json
import os

import requests
from dotenv import load_dotenv

load_dotenv(os.environ.get("OPS_ENV_PATH", ".env"))

TOPICS_DIR = os.environ.get(
    "OPS_TOPICS_DIR",
    os.path.join(os.path.dirname(__file__), "..", "..", "topics"),
)
OUTPUT_DIR = os.environ.get(
    "OPS_OUTPUT_DIR",
    os.path.join(os.path.dirname(__file__), "..", "..", "output"),
)
KNOWLEDGE_DIR = os.environ.get(
    "OPS_KNOWLEDGE_DIR",
    os.path.join(os.path.dirname(__file__), "..", "..", "knowledge"),
)
OPENAI_API_BASE = os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:8317/v1")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-5.4-mini")


def load_topics(category: str) -> list:
    path = os.path.join(TOPICS_DIR, f"{category}.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)["topics"]


def load_knowledge_context() -> str:
    """Load pricing and payment data from knowledge base for prompt injection."""
    context_parts = []
    pricing_path = os.path.join(KNOWLEDGE_DIR, "market_pricing_2026.json")
    if os.path.exists(pricing_path):
        with open(pricing_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        lines = [f"数据更新日期：{data['_meta']['updated']}"]
        for key, prod in data["products"].items():
            plans = ", ".join(
                f"{p['name']}(${p.get('usd_monthly', '?')}/月)" for p in prod["plans"]
            )
            lines.append(f"- {prod['provider']}: {plans}")
        context_parts.append("【产品定价】\n" + "\n".join(lines))

    payment_path = os.path.join(KNOWLEDGE_DIR, "payment_landscape.md")
    if os.path.exists(payment_path):
        with open(payment_path, "r", encoding="utf-8") as f:
            content = f.read()
        sections = content.split("\n## ")
        summary = "\n## ".join(sections[:3])
        if len(summary) > 1500:
            summary = summary[:1500] + "..."
        context_parts.append("【支付环境】\n" + summary)

    return "\n\n".join(context_parts)


def build_article_prompt(topic: dict) -> str:
    knowledge = load_knowledge_context()
    return (
        f"请按以下要求撰写一篇微信公众号文章，输出纯 Markdown 格式。\n\n"
        f"## 知识库参考数据\n{knowledge}\n\n"
        f"## 文章任务\n"
        f"标题：{topic['title']}\n"
        f"要求：{topic['prompt']}\n\n"
        f"## 格式规范\n"
        f"- 使用 Markdown 标题（## 二级标题、### 三级标题），不要用一级标题\n"
        f"- 适当使用粗体、列表、引用块增强可读性\n"
        f"- 段落之间空一行\n"
        f"- 关键数据用**粗体**突出\n"
        f"- 段落简短，适合手机阅读（每段不超过4行）\n"
        f"- 结尾加明确的行动建议（不要空泛总结）\n"
        f"- 不要包含图片链接或外部 URL\n"
        f"- 不要包含任何 HTML 标签\n"
        f"- 字数控制在 2000-2500 字\n"
        f"- 文末标注：本文由 AI 辅助生成，经人工审核编辑"
    )


def generate_article(topic: dict) -> dict:
    api_key = OPENAI_API_KEY
    if not api_key or "xxx" in api_key:
        raise RuntimeError("OPENAI_API_KEY 未配置")

    prompt = build_article_prompt(topic)
    resp = requests.post(
        f"{OPENAI_API_BASE}/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": OPENAI_MODEL,
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    content = data["choices"][0]["message"]["content"]
    return {"topic_id": topic["id"], "markdown": content, "status": "ok"}


def run(category: str = "subscription_guides", count: int = 3, dry_run: bool = False) -> list[dict]:
    topics = load_topics(category)[:count]
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    results = []
    for i, topic in enumerate(topics):
        print(f"[{i + 1}/{len(topics)}] {topic['title']}")
        if dry_run:
            prompt = build_article_prompt(topic)
            print(f"  Prompt: {prompt[:80]}...")
            results.append({"topic_id": topic["id"], "status": "dry_run", "prompt": prompt})
            continue

        result = generate_article(topic)
        output_path = os.path.join(OUTPUT_DIR, f"{topic['id']}.md")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result["markdown"])
        result["output_path"] = output_path
        results.append(result)
        print(f"  Result: {result['status']} -> {output_path}")

    if not dry_run:
        print(f"\nDone: {sum(1 for r in results if r['status'] == 'ok')}/{len(results)} succeeded")
    return results


def main():
    parser = argparse.ArgumentParser(description="批量生成公众号文章")
    parser.add_argument("--category", default="subscription_guides")
    parser.add_argument("--count", type=int, default=3)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    run(args.category, args.count, args.dry_run)


if __name__ == "__main__":
    main()
