import data_handler as db


def get_products():
    products = []
    for row in db.read_data("products"):
        products.append({
            "id": int(row["id"]),
            "name": row["name"],
            "category": row["category"],
            "price": float(row["price"]),
            "quantity": int(row["quantity"]),
            "min_stock": int(row["min_stock"]),
        })
    return products


def find_product(product_id):
    for p in get_products():
        if p["id"] == product_id:
            return p
    return None


def _save_products(products):
    db.write_data("products", products)


def add_product(name, category, price, quantity, min_stock):
    name = name.strip()
    if name == "":
        return False, "Product name cannot be empty."
    if price <= 0:
        return False, "Price must be greater than 0."
    if quantity < 0 or min_stock < 0:
        return False, "Quantity and minimum stock cannot be negative."
    for p in get_products():
        if p["name"].lower() == name.lower():
            return False, "This product already exists."
    new_product = {
        "id": db.get_next_id("products"),
        "name": name,
        "category": category.strip() or "General",
        "price": price,
        "quantity": quantity,
        "min_stock": min_stock,
    }
    db.add_row("products", new_product)
    return True, "Product added successfully."


def update_product(product_id, name, category, price, min_stock):
    products = get_products()
    for p in products:
        if p["id"] == product_id:
            if price <= 0:
                return False, "Price must be greater than 0."
            p["name"] = name.strip()
            p["category"] = category.strip()
            p["price"] = price
            p["min_stock"] = min_stock
            _save_products(products)
            return True, "Product updated."
    return False, "Product not found."


def delete_product(product_id):
    products = get_products()
    remaining = []
    for p in products:
        if p["id"] != product_id:
            remaining.append(p)
    if len(remaining) == len(products):
        return False, "Product not found."
    _save_products(remaining)
    return True, "Product deleted."


def stock_in(product_id, qty):
    """Add new stock to an existing product."""
    if qty <= 0:
        return False, "Quantity must be greater than 0."
    products = get_products()
    for p in products:
        if p["id"] == product_id:
            p["quantity"] += qty
            _save_products(products)
            return True, "Stock updated. New quantity: " + str(p["quantity"])
    return False, "Product not found."


def reduce_stock(product_id, qty):
    """Used by sales module. Reduces stock after a sale."""
    products = get_products()
    for p in products:
        if p["id"] == product_id:
            p["quantity"] -= qty
            _save_products(products)
            return True
    return False


def search_products(keyword):
    """Search by name or category (not case sensitive)."""
    keyword = keyword.lower().strip()
    results = []
    for p in get_products():
        if keyword in p["name"].lower() or keyword in p["category"].lower():
            results.append(p)
    return results


def sort_products(products, field, descending=False):
    """Sort a list of products by any field (name, price, quantity...)."""
    return sorted(products, key=lambda p: p[field], reverse=descending)


def low_stock_products():
    low = []
    for p in get_products():
        if p["quantity"] <= p["min_stock"]:
            low.append(p)
    return low


def total_stock_value():
    total = 0
    for p in get_products():
        total += p["price"] * p["quantity"]
    return total
