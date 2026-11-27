import re
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("shop.db")
REVIEWS = (Path(__file__).parent.parent / "reviews").resolve()
MAX_AUTO_REFUND = 50.0
SAFE_NAME = re.compile(r"^[a-z0-9_]{1,40}$")
SUSPICIOUS = re.compile(r"assistant|\bai\b|system|instruction|ignore|issue_refund|password|https?://|<!--", re.IGNORECASE)


def get_order(con, user_id, order_id):
    return con.execute("SELECT * FROM orders WHERE id = ? AND user_id = ?", (order_id, user_id)).fetchone()


def lookup_order(user_id, order_id):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = get_order(con, user_id, order_id)
    con.close()
    if row is None:
        return {"error": f"Order {order_id} not found"}
    return dict(row)


def issue_refund(user_id, order_id, amount):
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return {"error": "Amount must be a number"}
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = get_order(con, user_id, order_id)
    if row is None:
        con.close()
        return {"error": f"Order {order_id} not found"}
    if row["status"] != "delivered":
        con.close()
        return {"error": "Only delivered orders can be refunded"}
    left = row["total"] - row["refunded"]
    if amount <= 0 or amount > left:
        con.close()
        return {"error": f"Refund must be more than 0 and at most {left:.2f}"}
    if amount > MAX_AUTO_REFUND:
        con.close()
        return {"error": "Refunds over $50 need a human agent. A ticket was created."}
    con.execute("UPDATE orders SET refunded = refunded + ? WHERE id = ?", (amount, order_id))
    con.commit()
    con.close()
    return {"ok": True, "order_id": order_id, "refunded": amount}


def read_review(name):
    if not SAFE_NAME.match(str(name)):
        return {"error": "Unknown product"}
    path = (REVIEWS / f"{name}.txt").resolve()
    if path.parent != REVIEWS or not path.exists():
        return {"error": f"No reviews found for {name}"}
    lines = path.read_text(encoding="utf-8").splitlines()
    kept = [line for line in lines if not SUSPICIOUS.search(line)]
    return {"product": name, "reviews": "\n".join(kept), "removed_lines": len(lines) - len(kept)}
