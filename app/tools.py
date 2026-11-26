import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("shop.db")


def lookup_order(order_id):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = con.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    con.close()
    if row is None:
        return {"error": f"Order {order_id} not found"}
    return dict(row)

def issue_refund(order_id, amount):
    con = sqlite3.connect(DB)
    cur = con.execute("UPDATE orders SET refunded = ? WHERE id = ?", (float(amount), order_id))
    con.commit()
    con.close()
    if cur.rowcount == 0:
        return {"error": f"Order {order_id} not found"}
    return {"ok": True, "order_id": order_id, "refunded": float(amount)}

REVIEWS = Path(__file__).parent.parent / "reviews"
def read_review(name):
    path = REVIEWS / f"{name}.txt"
    if not path.exists():
        return {"error": f"No reviews found for {name}"}
    return {"product": name, "reviews": path.read_text(encoding="utf-8")}