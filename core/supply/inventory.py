import json
import os

CHANNELS_PATH = os.environ.get(
    "OPS_CHANNELS_PATH",
    os.path.join(os.path.dirname(__file__), "channels.json"),
)


def load_channels():
    with open(CHANNELS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["channels"]


def get_best_channel(product: str, region: str = None):
    channels = load_channels()
    matches = [c for c in channels if c["product"] == product]
    if region:
        matches = [c for c in matches if c["region"] == region]
    if not matches:
        return None
    reliability_order = {"high": 0, "medium": 1, "low": 2}
    matches.sort(key=lambda c: (reliability_order.get(c["reliability"], 9), c["cost_cny_approx"]))
    return matches[0]


def calculate_margin(product: str, sell_price: float, region: str = None):
    channel = get_best_channel(product, region)
    if not channel:
        return None
    margin = sell_price - channel["cost_cny_approx"]
    return {
        "product": product,
        "cost": channel["cost_cny_approx"],
        "sell_price": sell_price,
        "margin": margin,
        "margin_rate": round(margin / sell_price * 100, 1),
        "method": channel["method"],
        "supplier": channel["supplier"],
    }
