from datetime import datetime
from uuid import uuid4
from .data_service import load_all, save_all

class InventoryError(Exception):
    pass

def _id(prefix):
    return f"{prefix}-{uuid4().hex[:8].upper()}"

def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def _find(rows, key, value):
    return next((r for r in rows if str(r.get(key)) == str(value)), None)

def _required(value, label):
    value = str(value or "").strip()
    if not value:
        raise InventoryError(f"{label} is required.")
    return value

def _number(value, label, minimum=0, allow_zero=True):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise InventoryError(f"{label} must be a valid number.")
    if n < minimum or (not allow_zero and n == 0):
        raise InventoryError(f"{label} must be {'greater than' if not allow_zero else 'at least'} {minimum}.")
    return n

def _save(d):
    save_all(d)
    return d

def dashboard():
    d = load_all()
    products = d["products"]
    return {
        "total_products": len(products),
        "total_categories": len(d["categories"]),
        "total_suppliers": len(d["suppliers"]),
        "total_stock": sum(int(p["quantity"]) for p in products),
        "inventory_cost": round(sum(float(p["purchase_price"])*int(p["quantity"]) for p in products), 2),
        "potential_revenue": round(sum(float(p["selling_price"])*int(p["quantity"]) for p in products), 2),
        "sales_revenue": round(sum(float(x["total_amount"]) for x in d["sales"]), 2),
        "purchase_value": round(sum(float(x["total_amount"]) for x in d["purchases"]), 2),
        "low_stock": sum(1 for p in products if 0 < int(p["quantity"]) <= int(p["reorder_level"])),
        "out_of_stock": sum(1 for p in products if int(p["quantity"]) == 0),
        "recent_sales": sorted(d["sales"], key=lambda x:x["sale_date"], reverse=True)[:5],
    }

def list_entity(entity, filters=None):
    d = load_all()
    if entity not in d:
        raise InventoryError("Unknown data collection.")
    rows = list(d[entity])
    filters = filters or {}
    if entity == "products":
        if filters.get("search"):
            q = filters["search"].lower()
            rows = [x for x in rows if q in x["product_name"].lower() or q in x["product_id"].lower()]
        for key in ("category_id", "supplier_id"):
            if filters.get(key): rows = [x for x in rows if x.get(key) == filters[key]]
        if filters.get("min_price") not in (None, ""):
            rows = [x for x in rows if float(x["selling_price"]) >= float(filters["min_price"])]
        if filters.get("max_price") not in (None, ""):
            rows = [x for x in rows if float(x["selling_price"]) <= float(filters["max_price"])]
        stock = filters.get("stock")
        if stock == "low": rows = [x for x in rows if 0 < int(x["quantity"]) <= int(x["reorder_level"])]
        elif stock == "out": rows = [x for x in rows if int(x["quantity"]) == 0]
        elif stock == "available": rows = [x for x in rows if int(x["quantity"]) > 0]
        sort = filters.get("sort", "name_asc")
        keys = {"name_asc":lambda x:x["product_name"].lower(),"name_desc":lambda x:x["product_name"].lower(),
                "price_asc":lambda x:float(x["selling_price"]),"price_desc":lambda x:float(x["selling_price"]),
                "qty_asc":lambda x:int(x["quantity"]),"qty_desc":lambda x:int(x["quantity"]),
                "purchase_asc":lambda x:float(x["purchase_price"])}
        if sort in keys: rows = sorted(rows, key=keys[sort], reverse=sort.endswith("_desc"))
    elif entity in ("categories", "suppliers"):
        q = filters.get("search","").lower()
        if q:
            fields = ("category_name","category_id") if entity=="categories" else ("supplier_name","supplier_id")
            rows = [x for x in rows if any(q in str(x.get(f,"")).lower() for f in fields)]
    return rows

def related_products():
    d=load_all()
    cats={x["category_id"]:x["category_name"] for x in d["categories"]}
    sups={x["supplier_id"]:x["supplier_name"] for x in d["suppliers"]}
    return [{**p,"category_name":cats.get(p["category_id"],"Unknown"),"supplier_name":sups.get(p.get("supplier_id"),"Not specified")} for p in d["products"]]

def add_entity(entity, payload):
    d=load_all()
    if entity == "categories":
        name=_required(payload.get("category_name"),"Category name")
        if any(x["category_name"].lower()==name.lower() for x in d[entity]): raise InventoryError("Category already exists.")
        row={"category_id":_id("CAT"),"category_name":name,"description":str(payload.get("description","")).strip()}
    elif entity == "suppliers":
        name=_required(payload.get("supplier_name"),"Supplier name")
        row={"supplier_id":_id("SUP"),"supplier_name":name,"contact_person":str(payload.get("contact_person","")).strip(),
             "phone":str(payload.get("phone","")).strip(),"email":str(payload.get("email","")).strip(),"address":str(payload.get("address","")).strip(),
             "website":str(payload.get("website","")).strip()}
    elif entity == "products":
        name=_required(payload.get("product_name"),"Product name")
        if not _find(d["categories"],"category_id",payload.get("category_id")): raise InventoryError("Select an existing category.")
        supplier_id=str(payload.get("supplier_id") or "").strip()
        if supplier_id and not _find(d["suppliers"],"supplier_id",supplier_id): raise InventoryError("Select an existing supplier or leave it blank.")
        row={"product_id":_id("PRD"),"product_name":name,"category_id":payload["category_id"],"supplier_id":supplier_id,
             "purchase_price":_number(payload.get("purchase_price"),"Purchase price"),
             "selling_price":_number(payload.get("selling_price"),"Selling price"),
             "quantity":int(_number(payload.get("quantity",0),"Quantity")),
             "reorder_level":int(_number(payload.get("reorder_level",5),"Reorder level"))}
        if row["selling_price"] <= 0: raise InventoryError("Selling price must be greater than zero.")
    else: raise InventoryError("This entity cannot be created here.")
    d[entity].append(row); _save(d); return row

def update_entity(entity, record_id, payload):
    d=load_all()
    id_key={"categories":"category_id","suppliers":"supplier_id","products":"product_id"}.get(entity)
    if not id_key: raise InventoryError("Unsupported entity.")
    row=_find(d[entity],id_key,record_id)
    if not row: raise InventoryError("Record not found.")
    if entity=="categories":
        row["category_name"]=_required(payload.get("category_name"),"Category name")
        row["description"]=str(payload.get("description","")).strip()
    elif entity=="suppliers":
        for k in ("supplier_name","contact_person","phone","email","address","website"):
            if k=="supplier_name": row[k]=_required(payload.get(k), "Supplier name")
            else: row[k]=str(payload.get(k,"")).strip()
    else:
        for k in ("product_name","category_id"):
            row[k]=_required(payload.get(k),k.replace("_"," ").title())
        row["supplier_id"]=str(payload.get("supplier_id") or "").strip()
        if not _find(d["categories"],"category_id",row["category_id"]):
            raise InventoryError("Category must exist.")
        if row["supplier_id"] and not _find(d["suppliers"],"supplier_id",row["supplier_id"]):
            raise InventoryError("Selected supplier does not exist.")
        for k in ("purchase_price","selling_price"):
            row[k]=_number(payload.get(k),k.replace("_"," ").title())
        for k in ("quantity","reorder_level"): row[k]=int(_number(payload.get(k),k.replace("_"," ").title()))
    _save(d); return row

def delete_entity(entity, record_id):
    d=load_all()
    id_key={"categories":"category_id","suppliers":"supplier_id","products":"product_id"}.get(entity)
    if not id_key: raise InventoryError("Unsupported entity.")
    row=_find(d[entity],id_key,record_id)
    if not row: raise InventoryError("Record not found.")
    if entity=="categories" and any(p["category_id"]==record_id for p in d["products"]): raise InventoryError("Cannot delete a category with products.")
    if entity=="suppliers":
        if any(p["supplier_id"]==record_id for p in d["products"]) or any(x["supplier_id"]==record_id for x in d["purchases"]):
            raise InventoryError("Cannot delete a supplier referenced by products or purchases.")
    if entity=="products" and (any(x["product_id"]==record_id for x in d["purchase_items"]+d["sale_items"]) or any(x["product_id"]==record_id for x in d["stock_movements"])):
        raise InventoryError("Cannot delete a product with transaction or stock history.")
    d[entity].remove(row); _save(d); return True

def create_purchase(payload):
    d=load_all()
    supplier_id=_required(payload.get("supplier_id"),"Supplier")
    if not _find(d["suppliers"],"supplier_id",supplier_id): raise InventoryError("Supplier does not exist.")
    items=payload.get("items") or []
    if not items: raise InventoryError("Add at least one purchase item.")
    purchase_id=_id("PUR"); total=0; new_items=[]
    for item in items:
        p=_find(d["products"],"product_id",item.get("product_id"))
        if not p: raise InventoryError("A selected product does not exist.")
        qty=int(_number(item.get("quantity"),"Quantity",1,False))
        cost=_number(item.get("unit_cost"),"Unit cost",0,False)
        subtotal=round(qty*cost,2); total+=subtotal
        new_items.append({"purchase_item_id":_id("PIT"),"purchase_id":purchase_id,"product_id":p["product_id"],"quantity":qty,"unit_cost":cost,"subtotal":subtotal})
    purchase={"purchase_id":purchase_id,"supplier_id":supplier_id,"purchase_date":_now(),"total_amount":round(total,2),"status":"CONFIRMED"}
    for it in new_items:
        p=_find(d["products"],"product_id",it["product_id"]); p["quantity"]+=it["quantity"]
        d["stock_movements"].append({"movement_id":_id("MOV"),"product_id":p["product_id"],"movement_type":"IN","quantity":it["quantity"],"reference_id":purchase_id,"movement_date":_now(),"reason":"Purchase received"})
    d["purchases"].append(purchase); d["purchase_items"].extend(new_items); _save(d)
    return purchase

def create_sale(payload):
    d=load_all()
    customer=_required(payload.get("customer_name"),"Customer name")
    items=payload.get("items") or []
    if not items: raise InventoryError("Add at least one sale item.")
    sale_id=_id("SAL"); total=0; new_items=[]
    # Validate all stock before changing any quantity.
    required={}
    for item in items:
        p=_find(d["products"],"product_id",item.get("product_id"))
        if not p: raise InventoryError("A selected product does not exist.")
        qty=int(_number(item.get("quantity"),"Quantity",1,False))
        required[p["product_id"]]=required.get(p["product_id"],0)+qty
        unit=float(p["selling_price"]); subtotal=round(qty*unit,2); total+=subtotal
        new_items.append({"sale_item_id":_id("SIT"),"sale_id":sale_id,"product_id":p["product_id"],"quantity":qty,"unit_price":unit,"subtotal":subtotal})
    for pid, qty in required.items():
        p=_find(d["products"],"product_id",pid)
        if int(p["quantity"]) < qty: raise InventoryError(f"Insufficient stock for {p['product_name']}. Available: {p['quantity']}.")
    sale={"sale_id":sale_id,"customer_name":customer,"sale_date":_now(),"total_amount":round(total,2)}
    for it in new_items:
        p=_find(d["products"],"product_id",it["product_id"]); p["quantity"]-=it["quantity"]
        d["stock_movements"].append({"movement_id":_id("MOV"),"product_id":p["product_id"],"movement_type":"OUT","quantity":it["quantity"],"reference_id":sale_id,"movement_date":_now(),"reason":"Customer sale"})
    d["sales"].append(sale); d["sale_items"].extend(new_items); _save(d)
    return sale

def adjust_stock(payload):
    d=load_all(); pid=_required(payload.get("product_id"),"Product")
    p=_find(d["products"],"product_id",pid)
    if not p: raise InventoryError("Product not found.")
    qty=int(_number(payload.get("quantity"),"Adjustment quantity",1,False))
    direction=payload.get("direction","increase")
    new_qty=int(p["quantity"])+(qty if direction=="increase" else -qty)
    if new_qty<0: raise InventoryError("Adjustment cannot make stock negative.")
    reason=_required(payload.get("reason"),"Adjustment reason")
    p["quantity"]=new_qty
    d["stock_movements"].append({"movement_id":_id("MOV"),"product_id":pid,"movement_type":"ADJUSTMENT","quantity":qty if direction=="increase" else -qty,"reference_id":"MANUAL","movement_date":_now(),"reason":reason})
    _save(d); return p

def joined_reports():
    d=load_all()
    products=related_products()
    product_map={p["product_id"]:p for p in products}
    suppliers={s["supplier_id"]:s["supplier_name"] for s in d["suppliers"]}
    purchases=[]
    for p in d["purchases"]:
        items=[{**it,"product_name":product_map.get(it["product_id"],{}).get("product_name","Unknown")} for it in d["purchase_items"] if it["purchase_id"]==p["purchase_id"]]
        purchases.append({**p,"supplier_name":suppliers.get(p["supplier_id"],"Unknown"),"items":items})
    sales=[]
    for s in d["sales"]:
        items=[{**it,"product_name":product_map.get(it["product_id"],{}).get("product_name","Unknown")} for it in d["sale_items"] if it["sale_id"]==s["sale_id"]]
        sales.append({**s,"items":items})
    movements=[{**m,"product_name":product_map.get(m["product_id"],{}).get("product_name","Unknown")} for m in d["stock_movements"]]
    return {"products":products,"purchases":purchases,"sales":sales,"movements":movements}


def filter_transactions(filters=None):
    d=load_all(); filters=filters or {}
    kind=filters.get("type","all")
    joined=joined_reports()
    results=[]
    if kind in ("all","purchase"):
        for row in joined["purchases"]:
            results.append({"type":"Purchase","id":row["purchase_id"],"date":row["purchase_date"],"party":row["supplier_name"],"total":row["total_amount"],"items":row["items"],"supplier_id":row["supplier_id"]})
    if kind in ("all","sale"):
        for row in joined["sales"]:
            results.append({"type":"Sale","id":row["sale_id"],"date":row["sale_date"],"party":row["customer_name"],"total":row["total_amount"],"items":row["items"],"supplier_id":""})
    if filters.get("from"):
        results=[x for x in results if x["date"][:10]>=filters["from"]]
    if filters.get("to"):
        results=[x for x in results if x["date"][:10]<=filters["to"]]
    if filters.get("supplier_id"):
        results=[x for x in results if x["supplier_id"]==filters["supplier_id"]]
    if filters.get("product_id"):
        results=[x for x in results if any(it["product_id"]==filters["product_id"] for it in x["items"])]
    sort=filters.get("sort","date_desc")
    sort_keys={"date_asc":lambda x:x["date"],"date_desc":lambda x:x["date"],"total_asc":lambda x:float(x["total"]),"total_desc":lambda x:float(x["total"])}
    if sort in sort_keys: results=sorted(results,key=sort_keys[sort],reverse=sort.endswith("_desc"))
    return results

def reports():
    d=load_all(); joined=joined_reports(); products=d["products"]
    qty_sold={}
    for it in d["sale_items"]: qty_sold[it["product_id"]]=qty_sold.get(it["product_id"],0)+it["quantity"]
    best=max(products,key=lambda p:qty_sold.get(p["product_id"],0),default=None)
    supplier_totals={}
    for purchase in d["purchases"]: supplier_totals[purchase["supplier_id"]]=supplier_totals.get(purchase["supplier_id"],0)+purchase["total_amount"]
    supplier_names={s["supplier_id"]:s["supplier_name"] for s in d["suppliers"]}
    purchase_qty={}
    for it in d["purchase_items"]: purchase_qty[it["product_id"]]=purchase_qty.get(it["product_id"],0)+it["quantity"]
    most=max(products,key=lambda p:purchase_qty.get(p["product_id"],0),default=None)
    return {
      "inventory":{"total_products":len(products),"total_categories":len(d["categories"]),"total_stock":sum(p["quantity"] for p in products),
        "purchase_value":round(sum(p["purchase_price"]*p["quantity"] for p in products),2),"potential_selling_value":round(sum(p["selling_price"]*p["quantity"] for p in products),2),
        "low_stock":[p for p in products if 0<p["quantity"]<=p["reorder_level"]],"out_of_stock":[p for p in products if p["quantity"]==0],
        "highest_priced":max(products,key=lambda p:p["selling_price"],default=None),"lowest_priced":min(products,key=lambda p:p["selling_price"],default=None)},
      "supplier":{"total_suppliers":len(d["suppliers"]),"totals":[{"supplier":supplier_names.get(k,"Unknown"),"purchase_value":round(v,2),"products_supplied":sum(1 for p in products if p["supplier_id"]==k)} for k,v in supplier_totals.items()],
        "highest_purchase_supplier":max(supplier_totals,key=supplier_totals.get,default=None)},
      "sales":{"transactions":len(d["sales"]),"revenue":round(sum(s["total_amount"] for s in d["sales"]),2),"products_sold":sum(qty_sold.values()),
        "best_selling_product":best,"highest_value_sale":max(d["sales"],key=lambda s:s["total_amount"],default=None),
        "by_date":_group(d["sales"],"sale_date","total_amount")},
      "purchase":{"transactions":len(d["purchases"]),"expenditure":round(sum(p["total_amount"] for p in d["purchases"]),2),"most_frequently_purchased":most,
        "by_supplier":[{"supplier":supplier_names.get(k,"Unknown"),"total":round(v,2)} for k,v in supplier_totals.items()]},
      "joined":joined
    }

def _group(rows,date_key,value_key):
    groups={}
    for row in rows:
        key=str(row[date_key])[:10]; groups[key]=groups.get(key,0)+float(row[value_key])
    return [{"date":k,"total":round(v,2)} for k,v in sorted(groups.items())]

def relationship_query(kind, record_id):
    d=load_all()
    if kind=="category_products": return [p for p in related_products() if p["category_id"]==record_id]
    if kind=="supplier_products": return [p for p in related_products() if p["supplier_id"]==record_id]
    if kind=="supplier_purchases": return [p for p in joined_reports()["purchases"] if p["supplier_id"]==record_id]
    if kind=="sale_items":
        names={p["product_id"]:p["product_name"] for p in d["products"]}
        return [{**x,"product_name":names.get(x["product_id"],"Unknown")} for x in d["sale_items"] if x["sale_id"]==record_id]
    if kind=="product_transactions":
        purchases=[x for x in joined_reports()["purchases"] if any(i["product_id"]==record_id for i in x["items"])]
        sales=[x for x in joined_reports()["sales"] if any(item["product_id"]==record_id for item in x.get("items",[]))]
        movements=[x for x in joined_reports()["movements"] if x["product_id"]==record_id]
        return {"purchases":purchases,"sales":sales,"movements":movements}
    raise InventoryError("Unknown relationship query.")
