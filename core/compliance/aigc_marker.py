"""
AIGC 标识模块
依据：国家网信办《人工智能生成合成内容标识办法》(2025.9.1 施行)
要求：AI生成或AI辅助生成的内容需显著标识
"""

import json
import os

_DEFAULT_LABELS = {
    "video_suffix": "\n\n⚡ 本视频由AI辅助生成内容",
    "article_header": "> 本文部分内容由AI辅助生成，经人工审核编辑。\n\n",
    "description_label": " | AI辅助生成内容",
}


def _load_labels():
    labels_path = os.environ.get("OPS_AIGC_LABELS")
    if labels_path and os.path.isfile(labels_path):
        with open(labels_path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        merged = dict(_DEFAULT_LABELS)
        merged.update(loaded)
        return merged
    return dict(_DEFAULT_LABELS)


AIGC_VIDEO_SUFFIX = _load_labels()["video_suffix"]
AIGC_ARTICLE_HEADER = _load_labels()["article_header"]
AIGC_DESCRIPTION_LABEL = _load_labels()["description_label"]


def add_aigc_label_to_description(description: str) -> str:
    if "AI辅助" in description or "AIGC" in description:
        return description
    return description + AIGC_DESCRIPTION_LABEL


def get_video_aigc_suffix() -> str:
    return AIGC_VIDEO_SUFFIX


def get_article_aigc_header() -> str:
    return AIGC_ARTICLE_HEADER


def ensure_aigc_compliance(content_type: str, text: str) -> str:
    if content_type == "video_description":
        return add_aigc_label_to_description(text)
    if content_type == "article":
        if not text.startswith(AIGC_ARTICLE_HEADER):
            return AIGC_ARTICLE_HEADER + text
        return text
    return text
