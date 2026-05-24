"""
交付 SOP 管理
可配置交付流程，通过 OPS_DELIVERY_STEPS 环境变量指向 JSON 配置文件。
默认流程: ["started", "completed"]
"""

import json
import os

from core.crm.models import get_db, record_delivery_step

_DEFAULT_STEPS = ["started", "completed"]


def _load_delivery_steps():
    steps_path = os.environ.get("OPS_DELIVERY_STEPS")
    if steps_path and os.path.isfile(steps_path):
        with open(steps_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and "steps" in data:
            return data["steps"]
    return list(_DEFAULT_STEPS)


DELIVERY_STEPS = _load_delivery_steps()


def get_delivery_status(order_id, db_path=None):
    conn = get_db(db_path)
    rows = conn.execute(
        "SELECT step, timestamp, evidence FROM deliveries WHERE order_id=? ORDER BY timestamp, id",
        (order_id,),
    ).fetchall()
    conn.close()

    completed = [dict(r) for r in rows]
    completed_steps = [r["step"] for r in completed]
    next_step = None
    for step in DELIVERY_STEPS:
        if step not in completed_steps:
            next_step = step
            break

    return {
        "order_id": order_id,
        "completed_steps": completed,
        "next_step": next_step,
        "is_complete": next_step is None,
        "progress": f"{len(completed_steps)}/{len(DELIVERY_STEPS)}",
    }


def advance_delivery(order_id, evidence="", db_path=None):
    status = get_delivery_status(order_id, db_path)
    if status["is_complete"]:
        return {"error": "already_complete"}
    record_delivery_step(order_id, status["next_step"], evidence, db_path)
    return get_delivery_status(order_id, db_path)
