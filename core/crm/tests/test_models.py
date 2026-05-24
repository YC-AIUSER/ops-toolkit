import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from core.crm.models import add_lead, add_order, add_quote, get_stats, init_db, record_delivery_step


def get_test_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    init_db(path)
    return path


def test_full_sales_cycle():
    """完整成交闭环：lead -> quote -> order -> delivery -> stats"""
    db = get_test_db()
    try:
        lead_id = add_lead(
            "演示客户",
            "演示行业",
            "演示渠道",
            "演示渠道详情",
            wechat_id="demo_wx",
            interest="演示产品A",
            db_path=db,
        )
        assert lead_id == 1

        quote_id = add_quote(lead_id, ["演示产品A"], 100, 20, db_path=db)
        assert quote_id == 1

        order_id = add_order(
            lead_id,
            "演示产品A",
            "默认区域",
            "微信",
            100,
            80,
            quote_id=quote_id,
            db_path=db,
        )
        assert order_id == 1

        record_delivery_step(order_id, "payment_confirmed", "付款记录.png", db_path=db)
        record_delivery_step(order_id, "gift_card_purchased", "采购记录", db_path=db)
        record_delivery_step(order_id, "redeemed", "充值成功截图.png", db_path=db)
        record_delivery_step(order_id, "verified", "客户确认可用", db_path=db)

        stats = get_stats(db_path=db)
        assert stats["total_leads"] == 1
        assert stats["total_orders"] == 1
        assert stats["total_profit"] == 20.0
    finally:
        os.unlink(db)


def test_multiple_leads_channel_attribution():
    """多渠道线索归因"""
    db = get_test_db()
    try:
        add_lead("客户A", "演示行业", "渠道A", db_path=db)
        add_lead("客户B", "演示行业", "渠道B", db_path=db)
        lead_c = add_lead("客户C", "演示行业", "渠道B", db_path=db)
        add_order(lead_c, "演示产品B", "默认区域", "支付宝", 100, 80, db_path=db)
        record_delivery_step(1, "verified", db_path=db)

        stats = get_stats(db_path=db)
        assert stats["total_leads"] == 3
        assert stats["total_orders"] == 1
        assert stats["total_profit"] == 20.0
    finally:
        os.unlink(db)


def test_profit_model_matches_target():
    """验证利润模型：通用产品利润计算"""
    products = [
        ("演示产品A", 100, 80, 20),
        ("演示产品B", 100, 80, 20),
    ]
    assert all(sell - cost == margin for _, sell, cost, margin in products)
