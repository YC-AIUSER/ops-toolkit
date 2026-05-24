from core.compliance.aigc_marker import (
    add_aigc_label_to_description,
    get_article_aigc_header,
    get_video_aigc_suffix,
)


def test_video_description_label():
    desc = "测试视频描述内容"
    result = add_aigc_label_to_description(desc)
    assert "AI" in result or "AIGC" in result
    assert desc in result


def test_idempotent():
    desc = "内容 | AI辅助生成内容"
    result = add_aigc_label_to_description(desc)
    assert result == desc


def test_video_suffix():
    suffix = get_video_aigc_suffix()
    assert "AI" in suffix


def test_article_header():
    header = get_article_aigc_header()
    assert "AI" in header or "人工智能" in header
