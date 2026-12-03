from datetime import datetime
import data_handler as db


def get_customers():
    customers = []
    for row in db.read_data("customers"):
        customers.append({
            "id": int(row["id"]),
            "name": row["name"],
            "phone": row["phone"],
            "balance": float(row["balance"]),
        })
    return customers


def find_customer(customer_id):
    for c in get_customers():
        if c["id"] == customer_id:
            return c
    return None


def add_customer(name, phone):
    name = name.strip()
    phone = phone.strip()
    if name == "":
        return False, "Customer name cannot be empty."
    if phone != "" and not phone.isdigit():
        return False, "Phone number must contain digits only."
    new_customer = {
        "id": db.get_next_id("customers"),
        "name": name,
        "phone": phone,
        "balance": 0,
    }
    db.add_row("customers", new_customer)
    return True, "Customer added."


def _change_balance(customer_id, amount):
    """amount can be + (udhaar) or - (payment)."""
    customers = get_customers()
    for c in customers:
        if c["id"] == customer_id:
            c["balance"] += amount
            db.write_data("customers", customers)
            return True
    return False


def _write_ledger(customer_id, entry_type, amount, note):
    db.add_row("khata", {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "customer_id": customer_id,
        "type": entry_type,
        "amount": amount,
        "note": note,
    })


def give_udhaar(customer_id, amount, note=""):
    if amount <= 0:
        return False, "Amount must be greater than 0."
    if find_customer(customer_id) is None:
        return False, "Customer not found."
    _change_balance(customer_id, amount)
    _write_ledger(customer_id, "Udhaar", amount, note)
    return True, "Udhaar recorded."


def receive_payment(customer_id, amount, note=""):
    if amount <= 0:
        return False, "Amount must be greater than 0."
    customer = find_customer(customer_id)
    if customer is None:
        return False, "Customer not found."
    if amount > customer["balance"]:
        return False, "Payment is more than the pending balance (Rs " + str(customer["balance"]) + ")."
    _change_balance(customer_id, -amount)
    _write_ledger(customer_id, "Payment", amount, note)
    return True, "Payment received."


def get_ledger(customer_id):
    """All khata entries of one customer."""
    entries = []
    for row in db.read_data("khata"):
        if int(row["customer_id"]) == customer_id:
            entries.append(row)
    return entries


def total_udhaar():
    total = 0
    for c in get_customers():
        total += c["balance"]
    return total
