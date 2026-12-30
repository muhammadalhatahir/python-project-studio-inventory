import json
from pathlib import Path
from threading import RLock

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ENTITY_FILES = {
    "categories": "categories.json",
    "suppliers": "suppliers.json",
    "products": "products.json",
    "purchases": "purchases.json",
    "purchase_items": "purchase_items.json",
    "sales": "sales.json",
    "sale_items": "sale_items.json",
    "stock_movements": "stock_movements.json",
}
_lock = RLock()

class DataError(Exception):
    pass

def load_all():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    result = {}
    with _lock:
        for key, filename in ENTITY_FILES.items():
            path = DATA_DIR / filename
            if not path.exists():
                path.write_text("[]", encoding="utf-8")
            try:
                value = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(value, list):
                    raise ValueError("Root JSON value must be a list")
                result[key] = value
            except (json.JSONDecodeError, ValueError) as exc:
                raise DataError(f"{filename} is invalid: {exc}. Restore a valid JSON list before continuing.") from exc
    return result

def save_all(data):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with _lock:
        for key, filename in ENTITY_FILES.items():
            path = DATA_DIR / filename
            temp = path.with_suffix(".json.tmp")
            temp.write_text(json.dumps(data.get(key, []), indent=2, ensure_ascii=False), encoding="utf-8")
            temp.replace(path)


def ensure_default_catalog():
    """Populate starter categories and example wholesale suppliers on first launch."""
    data = load_all()
    changed = False
    if not data["categories"] and not data["products"]:
        names = [
            "Electronics", "Mobile Phones & Accessories", "Computers & Laptops",
            "Home & Kitchen", "Clothing & Fashion", "Beauty & Personal Care",
            "Health & Wellness", "Grocery & Food", "Sports & Fitness",
            "Toys & Games", "Automotive & Motorcycle", "Office & Stationery",
            "Furniture & Home Decor", "Tools & Hardware", "Baby & Kids Products",
        ]
        data["categories"] = [
            {"category_id": f"CAT-START-{i:02d}", "category_name": name,
             "description": "Starter category"}
            for i, name in enumerate(names, 1)
        ]
        changed = True
    if not data["suppliers"] and not data["products"]:
        suppliers = [
            ("Alibaba.com", "https://www.alibaba.com/"),
            ("AliExpress", "https://www.aliexpress.com/"),
            ("1688.com", "https://www.1688.com/"),
            ("Made-in-China.com", "https://www.made-in-china.com/"),
            ("Global Sources", "https://www.globalsources.com/"),
            ("DHgate", "https://www.dhgate.com/"),
            ("TradeKey", "https://www.tradekey.com/"),
            ("Wholesale Central", "https://www.wholesalecentral.com/"),
        ]
        data["suppliers"] = [
            {"supplier_id": f"SUP-START-{i:02d}", "supplier_name": name,
             "contact_person": "", "phone": "", "email": "", "address": "",
             "website": website}
            for i, (name, website) in enumerate(suppliers, 1)
        ]
        changed = True
    if changed:
        save_all(data)
    return data
