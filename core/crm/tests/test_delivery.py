import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from core.crm.delivery import DELIVERY_STEPS, advance_delivery, get_delivery_status
from core.crm.models import add_lead, add_order, init_db


def get_test_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    init_db(path)
    return path


def test_delivery_workflow():
    db = get_test_db()
    try:
        lead_id = add_lead("演示客户", "演示行业", "演示渠道", db_path=db)
        order_id = add_order(lead_id, "演示产品A", "默认区域", "微信", 100, 80, db_path=db)

        status = get_delivery_status(order_id, db_path=db)
        assert status["next_step"] == DELIVERY_STEPS[0]
        assert status["progress"] == f"0/{len(DELIVERY_STEPS)}"

        for i, _step in enumerate(DELIVERY_STEPS):
            result = advance_delivery(order_id, f"证据{i + 1}", db_path=db)
            if i < len(DELIVERY_STEPS) - 1:
                assert not result["is_complete"]
            else:
                assert result["is_complete"]
                assert result["progress"] == f"{len(DELIVERY_STEPS)}/{len(DELIVERY_STEPS)}"

        result = advance_delivery(order_id, db_path=db)
        assert "error" in result
    finally:
        os.unlink(db)
