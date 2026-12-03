import csv
import os

DATA_FOLDER = "data"

#  file path, column names
FILES = {
    "products": (os.path.join(DATA_FOLDER, "products.csv"),
                 ["id", "name", "category", "price", "quantity", "min_stock"]),
    "customers": (os.path.join(DATA_FOLDER, "customers.csv"),
                  ["id", "name", "phone", "balance"]),
    "sales": (os.path.join(DATA_FOLDER, "sales.csv"),
              ["id", "date", "product_id", "product_name", "qty", "total",
               "payment_type", "customer_id"]),
    "khata": (os.path.join(DATA_FOLDER, "khata.csv"),
              ["date", "customer_id", "type", "amount", "note"]),
}


def setup_files():
    """Create data folder and empty CSV files (with headers) if missing."""
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)
    for key in FILES:
        path, columns = FILES[key]
        if not os.path.exists(path):
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                writer.writeheader()


def read_data(key):
    """Return all rows of a file as a list of dictionaries."""
    setup_files()
    path, columns = FILES[key]
    rows = []
    try:
        with open(path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
    except FileNotFoundError:
        pass
    return rows


def write_data(key, rows):
    """Overwrite a file with the given list of dictionaries."""
    path, columns = FILES[key]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def add_row(key, row):
    """Append one dictionary as a new row."""
    setup_files()
    path, columns = FILES[key]
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writerow(row)


def get_next_id(key):
    """Return the next free id (highest id + 1)."""
    rows = read_data(key)
    highest = 0
    for row in rows:
        if int(row["id"]) > highest:
            highest = int(row["id"])
    return highest + 1
