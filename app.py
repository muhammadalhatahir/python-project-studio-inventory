from flask import Flask, render_template, request, jsonify
from services.inventory_service import *
from services.data_service import load_all, DataError, ensure_default_catalog

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

@app.get("/")
def index():
    try:
        ensure_default_catalog()
        return render_template("index.html")
    except DataError as exc:
        return render_template("error.html", message=str(exc)), 500

@app.get("/api/dashboard")
def api_dashboard(): return jsonify(dashboard())

@app.get("/api/data/<entity>")
def api_list(entity):
    entity=request.view_args["entity"]
    return jsonify(list_entity(entity, request.args.to_dict()))

@app.post("/api/data/<entity>")
def api_add(entity):
    try: return jsonify(add_entity(request.view_args["entity"], request.get_json(force=True))), 201
    except InventoryError as exc: return jsonify({"error":str(exc)}), 400

@app.put("/api/data/<entity>/<record_id>")
def api_update(entity, record_id):
    try: return jsonify(update_entity(request.view_args["entity"],request.view_args["record_id"],request.get_json(force=True)))
    except InventoryError as exc: return jsonify({"error":str(exc)}), 400

@app.delete("/api/data/<entity>/<record_id>")
def api_delete(entity, record_id):
    try: delete_entity(request.view_args["entity"],request.view_args["record_id"]); return jsonify({"success":True})
    except InventoryError as exc: return jsonify({"error":str(exc)}), 400

@app.post("/api/purchases")
def api_purchase():
    try: return jsonify(create_purchase(request.get_json(force=True))), 201
    except InventoryError as exc: return jsonify({"error":str(exc)}), 400

@app.post("/api/sales")
def api_sale():
    try: return jsonify(create_sale(request.get_json(force=True))), 201
    except InventoryError as exc: return jsonify({"error":str(exc)}), 400

@app.post("/api/stock/adjust")
def api_adjust():
    try: return jsonify(adjust_stock(request.get_json(force=True)))
    except InventoryError as exc: return jsonify({"error":str(exc)}), 400

@app.get("/api/reports")
def api_reports(): return jsonify(reports())

@app.get("/api/transactions")
def api_transactions(): return jsonify(filter_transactions(request.args.to_dict()))

@app.get("/api/relationships/<kind>/<record_id>")
def api_relationship(kind, record_id):
    try: return jsonify(relationship_query(request.view_args["kind"],request.view_args["record_id"]))
    except InventoryError as exc: return jsonify({"error":str(exc)}), 400

@app.get("/api/options")
def api_options():
    d=load_all()
    return jsonify({k:d[k] for k in ("categories","suppliers","products","purchases","sales")})

@app.get("/health")
def health(): return jsonify({"status":"ok"})

if __name__ == "__main__":
    app.run(debug=True)
