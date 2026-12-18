"""Tools the assistant can call. In production these would hit Shopify /
WooCommerce APIs; here a CSV stands in for the store database."""
import csv
import re
from pathlib import Path

ORDER_ID_RE = re.compile(r"\bNG[-\s]?(\d{3,6})\b", re.IGNORECASE)


def find_order_id(text: str) -> str | None:
    m = ORDER_ID_RE.search(text)
    return f"NG-{m.group(1)}" if m else None


def lookup_order(order_id: str, orders_csv: Path) -> dict | None:
    with open(orders_csv, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["order_id"].upper() == order_id.upper():
                return row
    return None


def format_order(order: dict) -> str:
    status = order["status"]
    msg = f"Order {order['order_id']} ({order['items']}) is **{status}**."
    if status == "shipped":
        msg += (f" It is with {order['carrier']}, tracking number {order['tracking_number']}, "
                f"estimated delivery {order['estimated_delivery']}.")
    elif status == "processing":
        msg += f" It will ship soon. Estimated delivery: {order['estimated_delivery']}."
    elif status == "delivered":
        msg += f" It was delivered on {order['estimated_delivery']}."
    elif status == "cancelled":
        msg += " If you did not cancel it, I can connect you with a human agent."
    return msg
