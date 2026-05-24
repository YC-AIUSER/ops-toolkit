import argparse
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from core.crm.models import add_lead, add_order, add_quote, init_db, record_delivery_step


def seed_demo(db_path: str | None = None) -> None:
    lead_id = add_lead(
        "演示客户",
        "演示行业",
        "演示渠道",
        "演示渠道详情",
        wechat_id="demo_wx",
        interest="演示产品",
        db_path=db_path,
    )
    quote_id = add_quote(lead_id, ["演示产品"], 100, 20, db_path=db_path)
    order_id = add_order(lead_id, "演示产品", "默认区域", "微信", 100, 80, quote_id=quote_id, db_path=db_path)
    for step, evidence in [
        ("started", "演示启动记录"),
        ("completed", "演示完成记录"),
    ]:
        record_delivery_step(order_id, step, evidence, db_path=db_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="初始化业务数据库")
    parser.add_argument("--demo", action="store_true", help="写入一条完整演示成交数据")
    parser.add_argument("--db", default=None, help="自定义 SQLite 数据库路径")
    args = parser.parse_args()

    init_db(args.db)
    if args.demo:
        seed_demo(args.db)
    print("数据库已初始化")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
