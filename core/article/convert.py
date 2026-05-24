"""
Markdown -> WeChat Official Account HTML.
WeChat editor does not support <style>, so CSS is inlined on elements.
Includes sanitization for script tags, event attributes, and external images.
"""

import re

import markdown

WECHAT_STYLES = {
    "h1": "font-size:22px;font-weight:bold;color:#1a1a1a;margin:28px 0 14px;padding-bottom:8px;border-bottom:1px solid #eee;",
    "h2": "font-size:20px;font-weight:bold;color:#1a1a1a;margin:32px 0 14px;padding-left:10px;border-left:4px solid #1890ff;",
    "h3": "font-size:17px;font-weight:bold;color:#333;margin:24px 0 10px;",
    "p": "font-size:15px;color:#333;line-height:2.0;margin:12px 0;letter-spacing:0.5px;",
    "li": "font-size:15px;color:#333;line-height:2.0;margin:6px 0;letter-spacing:0.5px;",
    "blockquote": "border-left:3px solid #1890ff;padding:12px 16px;color:#555;background:#f7f9fc;margin:16px 0;font-size:15px;line-height:1.8;",
    "pre": "background:#f5f5f5;padding:14px;border-radius:6px;overflow-x:auto;margin:16px 0;font-size:13px;",
    "code": "font-family:Menlo,Monaco,Consolas,monospace;font-size:13px;background:#f0f2f5;padding:2px 6px;border-radius:3px;color:#e8552d;",
    "a": "color:#576b95;text-decoration:none;",
    "img": "max-width:100%;height:auto;border-radius:8px;margin:16px 0;display:block;",
    "ul": "padding-left:20px;margin:10px 0;",
    "ol": "padding-left:20px;margin:10px 0;",
    "table": "border-collapse:collapse;width:100%;margin:16px 0;font-size:13px;overflow-x:auto;display:block;",
    "th": "border:1px solid #e8e8e8;padding:8px 10px;background:#f7f9fc;font-weight:bold;text-align:left;white-space:nowrap;",
    "td": "border:1px solid #e8e8e8;padding:8px 10px;white-space:nowrap;",
    "hr": "border:none;border-top:1px solid #eee;margin:28px 0;",
    "strong": "color:#1a1a1a;",
}

TAG_PATTERN = re.compile(r"<(h[1-6]|p|li|blockquote|pre|code|strong|em|a|img|ul|ol|table|th|td)(\s|>|/>)")
SCRIPT_PATTERN = re.compile(r"<script[\s>].*?</script>", re.DOTALL | re.IGNORECASE)
EVENT_ATTR_PATTERN = re.compile(r'\s+on\w+\s*=\s*"[^"]*"', re.IGNORECASE)
EVENT_ATTR_SINGLE = re.compile(r"\s+on\w+\s*=\s*'[^']*'", re.IGNORECASE)
EXTERNAL_IMG_PATTERN = re.compile(r'<img\s+[^>]*src\s*=\s*"https?://[^"]*"[^>]*/?\s*>', re.IGNORECASE)
WECHAT_CDN_DOMAINS = ("mmbiz.qpic.cn", "mmbiz.qlogo.cn")


def _is_wechat_cdn_img(img_tag: str) -> bool:
    return any(domain in img_tag for domain in WECHAT_CDN_DOMAINS)


def sanitize_html(html: str) -> str:
    html = SCRIPT_PATTERN.sub("", html)
    html = EVENT_ATTR_PATTERN.sub("", html)
    html = EVENT_ATTR_SINGLE.sub("", html)
    html = EXTERNAL_IMG_PATTERN.sub(
        lambda m: m.group(0) if _is_wechat_cdn_img(m.group(0)) else "", html
    )
    return html


def _inline_styles(html: str) -> str:
    def replace_tag(match):
        tag = match.group(1)
        rest = match.group(2)
        style = WECHAT_STYLES.get(tag, "")
        if not style:
            return match.group(0)
        if rest == ">":
            return f'<{tag} style="{style}">'
        if rest == "/>":
            return f'<{tag} style="{style}"/>'
        return f'<{tag} style="{style}"{rest}'

    return TAG_PATTERN.sub(replace_tag, html)


def md_to_wechat_html(md_text: str) -> str:
    if not md_text.strip():
        return ""

    extensions = ["tables", "fenced_code", "nl2br"]
    raw_html = markdown.markdown(md_text, extensions=extensions)
    sanitized = sanitize_html(raw_html)
    styled_html = _inline_styles(sanitized)

    return styled_html
