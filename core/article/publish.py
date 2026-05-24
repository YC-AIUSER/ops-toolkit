"""
Publish articles to WeChat Official Account drafts and freepublish.
wechatpy 1.8.x has no draft/freepublish helpers, so calls use client.post().
Usage: python publish.py --markdown output/sg001.md --title "Title" [--publish] [--dry-run]
"""

import argparse
import json
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv(os.environ.get("OPS_ENV_PATH", ".env"))

from core.article.convert import md_to_wechat_html
from core.compliance.aigc_marker import get_article_aigc_header

CONFIG_PATH = os.path.join(
    os.environ.get("OPS_CONFIG_DIR", os.path.join(os.path.dirname(__file__), '..', '..', 'config')),
    'platforms.json',
)
DEFAULT_COVER = os.path.join(
    os.environ.get("OPS_COVERS_DIR", os.path.join(os.path.dirname(__file__), '..', '..', 'covers')),
    'default_cover.png',
)

MAX_HTML_CHARS = 20000
MAX_HTML_BYTES = 1024 * 1024
MAX_IMAGE_BYTES = 10 * 1024 * 1024
ALLOWED_IMAGE_EXTS = {".bmp", ".png", ".jpeg", ".jpg", ".gif"}

AIGC_HTML_MARKER = md_to_wechat_html(get_article_aigc_header())

NO_PUBLISH_PERMISSION = {48001, 53504}


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_wechat_client():
    appid = os.environ.get("WECHAT_MP_APPID", "")
    secret = os.environ.get("WECHAT_MP_SECRET", "")
    if not appid or not secret:
        raise RuntimeError("WECHAT_MP_APPID 和 WECHAT_MP_SECRET 环境变量未配置")

    from wechatpy import WeChatClient

    return WeChatClient(appid, secret, timeout=30)


def validate_cover_path(path: str) -> None:
    if not os.path.exists(path):
        raise FileNotFoundError(f"封面文件不存在: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        raise ValueError(f"unsupported cover type: {ext}, allowed: {ALLOWED_IMAGE_EXTS}")
    if os.path.getsize(path) > MAX_IMAGE_BYTES:
        raise ValueError("cover image exceeds 10MB limit")


def validate_article_payload(payload: dict) -> None:
    if not payload.get("title"):
        raise ValueError("title is required")
    if not payload.get("thumb_media_id"):
        raise ValueError("thumb_media_id is required")
    content = payload.get("content", "")
    if len(content) > MAX_HTML_CHARS:
        raise ValueError(f"article content exceeds {MAX_HTML_CHARS} chars ({len(content)})")
    if len(content.encode("utf-8")) > MAX_HTML_BYTES:
        raise ValueError(f"article content exceeds {MAX_HTML_BYTES // 1024}KB")


def build_article_payload(
    title: str,
    html_content: str,
    author: str = "",
    thumb_media_id: str = "",
    digest: str = "",
) -> dict:
    if AIGC_HTML_MARKER not in html_content:
        html_content = AIGC_HTML_MARKER + html_content

    if not author:
        author = os.environ.get("WECHAT_MP_AUTHOR", "作者")

    return {
        "title": title,
        "author": author,
        "digest": digest or title[:54],
        "content": html_content,
        "thumb_media_id": thumb_media_id,
        "need_open_comment": 0,
        "only_fans_can_comment": 0,
    }


def upload_cover(client, cover_path: str) -> str:
    validate_cover_path(cover_path)
    with open(cover_path, "rb") as f:
        result = client.material.add("image", f)
    return result["media_id"]


def upload_content_image(client, image_path: str) -> str:
    """Upload an inline image for article content, returns a WeChat CDN URL."""
    validate_cover_path(image_path)
    with open(image_path, "rb") as f:
        result = client.post("media/uploadimg", files={"media": f})
    return result["url"]


def resolve_inline_images(client, md_content: str, md_dir: str) -> str:
    """Find all ![alt](path) in markdown, upload images, replace with WeChat URLs."""
    import re
    covers_dir = os.path.join(md_dir, "..", "covers")

    def replace_img(match):
        alt, src = match.group(1), match.group(2)
        if src.startswith("http"):
            return match.group(0)
        for base in [md_dir, covers_dir]:
            full = os.path.join(base, src)
            if os.path.exists(full):
                print(f"  上传内图: {src}")
                url = upload_content_image(client, full)
                return f"![{alt}]({url})"
        print(f"  [WARN] 图片未找到: {src}")
        return ""

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", replace_img, md_content)


def create_draft(client, payload: dict) -> str:
    result = client.post("draft/add", data={"articles": [payload]})
    return result["media_id"]


def submit_freepublish(client, draft_media_id: str) -> dict:
    from wechatpy.exceptions import WeChatClientException

    try:
        result = client.post("freepublish/submit", data={"media_id": draft_media_id})
        return {
            "status": "published",
            "publish_id": result.get("publish_id"),
            "msg_data_id": result.get("msg_data_id"),
        }
    except WeChatClientException as exc:
        if exc.errcode in NO_PUBLISH_PERMISSION:
            return {
                "status": "draft_created",
                "publish_note": "账号无发布权限，草稿已创建，请手动发布",
                "errcode": exc.errcode,
            }
        raise
    except requests.RequestException as exc:
        return {"status": "publish_failed", "error": f"network: {exc}"}


def publish_article(
    markdown_path: str,
    title: str,
    cover_path: str = "",
    do_publish: bool = False,
    dry_run: bool = False,
) -> dict:
    config = load_config()
    mp_config = config.get("platforms", {}).get("wechat_mp", {})

    if not dry_run and not mp_config.get("enabled", False):
        print("  [SKIP] wechat_mp 平台未启用")
        return {"status": "platform_disabled", "title": title}

    with open(markdown_path, "r", encoding="utf-8") as f:
        md_content = f.read()

    cover = cover_path or DEFAULT_COVER

    if dry_run:
        html_content = md_to_wechat_html(md_content)
        payload = build_article_payload(title=title, html_content=html_content, thumb_media_id="DRY_RUN")
        print(f"  [DRY-RUN] title={title}, content_len={len(payload['content'])}, cover={cover}")
        return {"status": "dry_run", "title": title, "content_length": len(payload["content"])}

    if do_publish and not mp_config.get("auto_publish", False):
        print("  [WARN] auto_publish 未启用，仅创建草稿")
        do_publish = False

    client = get_wechat_client()

    md_dir = os.path.dirname(os.path.abspath(markdown_path))
    md_content = resolve_inline_images(client, md_content, md_dir)
    html_content = md_to_wechat_html(md_content)

    print(f"  上传封面: {cover}")
    thumb_media_id = upload_cover(client, cover)

    payload = build_article_payload(
        title=title,
        html_content=html_content,
        thumb_media_id=thumb_media_id,
    )
    validate_article_payload(payload)

    print(f"  创建草稿: {title}")
    draft_id = create_draft(client, payload)
    result = {"status": "draft_created", "draft_media_id": draft_id, "title": title}

    if do_publish:
        print("  发布文章...")
        pub_result = submit_freepublish(client, draft_id)
        result.update(pub_result)
        if pub_result["status"] == "published":
            print(f"  [OK] 已发布 publish_id={pub_result.get('publish_id')}")
        elif pub_result["status"] == "draft_created":
            print(f"  [WARN] {pub_result.get('publish_note')}")
        else:
            print(f"  [ERROR] 发布失败: {pub_result.get('error')}")
    else:
        print(f"  [OK] 草稿已创建 draft_id={draft_id}，可在公众号后台发布")

    return result


def main():
    parser = argparse.ArgumentParser(description="发布文章到微信公众号")
    parser.add_argument("--markdown", required=True, help="Markdown 文件路径")
    parser.add_argument("--title", required=True, help="文章标题")
    parser.add_argument("--cover", default="", help="封面图片路径")
    parser.add_argument("--publish", action="store_true", help="创建草稿后立即发布（需认证服务号且 auto_publish=true）")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    publish_article(args.markdown, args.title, args.cover, args.publish, args.dry_run)


if __name__ == "__main__":
    main()
