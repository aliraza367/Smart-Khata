from datetime import datetime
import data_handler as db
import inventory
import khata


def make_sale(product_id, qty, payment_type, customer_id=None):
    """payment_type is 'Cash' or 'Udhaar'. Returns (success, message)."""
    product = inventory.find_product(product_id)
    if product is None:
        return False, "Product not found."
    if qty <= 0:
        return False, "Quantity must be greater than 0."
    if qty > product["quantity"]:
        return False, "Not enough stock. Available: " + str(product["quantity"])
    if payment_type == "Udhaar" and customer_id is None:
        return False, "Select a customer for udhaar sale."

    total = product["price"] * qty

    inventory.reduce_stock(product_id, qty)
    db.add_row("sales", {
        "id": db.get_next_id("sales"),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "product_id": product_id,
        "product_name": product["name"],
        "qty": qty,
        "total": total,
        "payment_type": payment_type,
        "customer_id": customer_id if customer_id is not None else "",
    })
    if payment_type == "Udhaar":
        khata.give_udhaar(customer_id, total, "Bought " + str(qty) + " x " + product["name"])
    return True, "Sale done. Total bill: Rs " + str(total)


def get_sales():
    sales = []
    for row in db.read_data("sales"):
        sales.append({
            "id": int(row["id"]),
            "date": row["date"],
            "product_name": row["product_name"],
            "qty": int(row["qty"]),
            "total": float(row["total"]),
            "payment_type": row["payment_type"],
        })
    return sales


def sales_today():
    today = datetime.now().strftime("%Y-%m-%d")
    total = 0
    for s in get_sales():
        if s["date"] == today:
            total += s["total"]
    return total


def sales_by_date():
    """Returns dictionary like {'2026-12-03': 1500.0}"""
    result = {}
    for s in get_sales():
        if s["date"] in result:
            result[s["date"]] += s["total"]
        else:
            result[s["date"]] = s["total"]
    return result


def top_products(limit=5):
    """Best selling products by quantity. Returns list of (name, qty)."""
    counts = {}
    for s in get_sales():
        name = s["product_name"]
        counts[name] = counts.get(name, 0) + s["qty"]
    ranked = sorted(counts.items(), key=lambda item: item[1], reverse=True)
    return ranked[:limit]
