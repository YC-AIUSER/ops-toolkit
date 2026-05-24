import argparse
import json

from core.crm.models import (
    add_lead,
    add_order,
    add_quote,
    get_channel_performance,
    get_stats,
    init_db,
    record_delivery_step,
)


def cmd_init(args):
    init_db(args.db)
    print("数据库已初始化")


def cmd_lead(args):
    lead_id = add_lead(
        args.name,
        args.industry,
        args.source,
        source_detail=args.source_detail,
        wechat_id=args.wechat_id,
        team_size=args.team_size,
        interest=args.interest,
        db_path=args.db,
    )
    print(f"lead_id={lead_id}")


def cmd_quote(args):
    quote_id = add_quote(args.lead_id, args.products, args.total_price, args.margin, args.valid_days, db_path=args.db)
    print(f"quote_id={quote_id}")


def cmd_order(args):
    order_id = add_order(
        args.lead_id,
        args.product,
        args.region,
        args.payment_method,
        args.amount_received,
        args.cost,
        quote_id=args.quote_id,
        db_path=args.db,
    )
    print(f"order_id={order_id}")


def cmd_delivery(args):
    record_delivery_step(args.order_id, args.step, args.evidence, db_path=args.db)
    print("delivery_step_recorded")


def cmd_stats(args):
    data = {
        "stats": get_stats(args.db),
        "channel_performance": get_channel_performance(args.db),
    }
    print(json.dumps(data, ensure_ascii=False, indent=2))


def build_parser():
    parser = argparse.ArgumentParser(description="CRM 管理工具")
    parser.add_argument("--db", default=None, help="自定义 SQLite 数据库路径")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="初始化数据库")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("lead", help="新增线索")
    p.add_argument("--name", required=True)
    p.add_argument("--industry", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--source-detail", default="")
    p.add_argument("--wechat-id", default="")
    p.add_argument("--team-size", type=int, default=1)
    p.add_argument("--interest", default="")
    p.set_defaults(func=cmd_lead)

    p = sub.add_parser("quote", help="新增报价")
    p.add_argument("--lead-id", type=int, required=True)
    p.add_argument("--products", nargs="+", required=True)
    p.add_argument("--total-price", type=float, required=True)
    p.add_argument("--margin", type=float, required=True)
    p.add_argument("--valid-days", type=int, default=7)
    p.set_defaults(func=cmd_quote)

    p = sub.add_parser("order", help="新增订单")
    p.add_argument("--lead-id", type=int, required=True)
    p.add_argument("--product", required=True)
    p.add_argument("--region", required=True)
    p.add_argument("--payment-method", required=True)
    p.add_argument("--amount-received", type=float, required=True)
    p.add_argument("--cost", type=float, required=True)
    p.add_argument("--quote-id", type=int, default=None)
    p.set_defaults(func=cmd_order)

    p = sub.add_parser("delivery", help="记录交付步骤")
    p.add_argument("--order-id", type=int, required=True)
    p.add_argument("--step", required=True)
    p.add_argument("--evidence", default="")
    p.set_defaults(func=cmd_delivery)

    p = sub.add_parser("stats", help="查看统计")
    p.set_defaults(func=cmd_stats)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
