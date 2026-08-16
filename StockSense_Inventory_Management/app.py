from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import csv
import os
from datetime import datetime, date

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "stocksense_dev_secret_key_college_project")

# ============================================================
# FILE PATHS & GLOBAL CONFIGURATION
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_csv_path():
    """Returns path to inventory.csv prioritizing data/ folder."""
    data_path = os.path.join(BASE_DIR, "data", "inventory.csv")
    if os.path.exists(data_path):
        return data_path
    return os.path.join(BASE_DIR, "inventory.csv")

# Power BI Embed Link (Can be customized via environment variable)
POWER_BI_EMBED_URL = os.environ.get(
    "POWER_BI_EMBED_URL",
    "https://app.powerbi.com/reportEmbed?reportId=3ec19a2e-4844-4483-ae0e-e3beac43b4fc&autoAuth=true&ctid=9dcd03d3-4ea9-41da-bd1e-bd8aa55e00a0"
)

CSV_HEADERS = [
    "Product_ID",
    "Product_Name",
    "Category",
    "Supplier",
    "Purchase_Date",
    "Quantity",
    "Unit_Price",
    "Selling_Price",
    "Reorder_Level",
    "Stock_Status",
    "Warehouse_Location",
    "Expiry_Date",
]

# ============================================================
# DATA UTILITIES & CSV ENGINE
# ============================================================
def to_number(value, default=0.0):
    if value is None:
        return default
    val_str = str(value).strip()
    if not val_str:
        return default
    for ch in ["₹", ",", "$", "€", "£"]:
        val_str = val_str.replace(ch, "")
    try:
        return float(val_str.strip())
    except (ValueError, TypeError):
        return default

def to_int(value, default=0):
    return int(round(to_number(value, default)))

def parse_date(value):
    if not value:
        return None
    val_str = str(value).strip()
    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%Y/%m/%d",
        "%d-%m-%y",
        "%d/%m/%y",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(val_str, fmt).date()
        except ValueError:
            continue
    return None

def load_inventory():
    """Reads all rows from inventory.csv safely."""
    csv_file = get_csv_path()
    if not os.path.exists(csv_file):
        return [], CSV_HEADERS

    with open(csv_file, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or CSV_HEADERS
        rows = []
        for r in reader:
            cleaned_row = {k.strip(): (v.strip() if v is not None else "") for k, v in r.items() if k}
            rows.append(cleaned_row)
        return rows, fieldnames

def save_inventory(rows):
    """Writes all rows back to inventory.csv atomically."""
    csv_file = get_csv_path()
    with open(csv_file, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for r in rows:
            clean_dict = {col: str(r.get(col, "")).strip() for col in CSV_HEADERS}
            writer.writerow(clean_dict)

def generate_next_product_id(rows):
    """Generates the next sequential Product_ID like P1001."""
    max_num = 0
    for r in rows:
        pid = str(r.get("Product_ID", "")).strip().upper()
        if pid.startswith("P"):
            digits = "".join(filter(str.isdigit, pid[1:]))
            if digits.isdigit():
                num = int(digits)
                if num > max_num:
                    max_num = num
    return f"P{max_num + 1:04d}"

# ============================================================
# COMPREHENSIVE ANALYTICS & STATS CALCULATION
# ============================================================
def get_analytics_data():
    rows, columns = load_inventory()
    today = date.today()

    total_records = len(rows)
    total_quantity = sum(to_int(r.get("Quantity")) for r in rows)
    inventory_cost_value = sum(to_int(r.get("Quantity")) * to_number(r.get("Unit_Price")) for r in rows)
    potential_sales_value = sum(to_int(r.get("Quantity")) * to_number(r.get("Selling_Price")) for r in rows)
    gross_profit = potential_sales_value - inventory_cost_value
    profit_margin = ((gross_profit / potential_sales_value) * 100) if potential_sales_value > 0 else 0.0

    categories = set()
    suppliers = set()
    warehouses = set()

    low_stock_count = 0
    in_stock_count = 0
    expired_count = 0
    expiring_soon_count = 0
    expiring_30_count = 0

    category_stats = {}
    supplier_stats = {}
    warehouse_stats = {}
    low_stock_items = []
    expiring_items = []

    for r in rows:
        pid = r.get("Product_ID", "")
        name = r.get("Product_Name", "")
        cat = r.get("Category", "Uncategorized") or "Uncategorized"
        sup = r.get("Supplier", "Unknown") or "Unknown"
        wh = r.get("Warehouse_Location", "Unassigned") or "Unassigned"
        qty = to_int(r.get("Quantity"))
        u_price = to_number(r.get("Unit_Price"))
        s_price = to_number(r.get("Selling_Price"))
        reorder = to_int(r.get("Reorder_Level"))
        exp_date_obj = parse_date(r.get("Expiry_Date"))

        categories.add(cat)
        suppliers.add(sup)
        warehouses.add(wh)

        item_cost = qty * u_price
        item_sales = qty * s_price
        item_profit = item_sales - item_cost

        # Stock status
        if qty <= reorder:
            low_stock_count += 1
            low_stock_items.append({
                "Product_ID": pid,
                "Product_Name": name,
                "Category": cat,
                "Supplier": sup,
                "Quantity": qty,
                "Reorder_Level": reorder,
                "Deficit": reorder - qty if reorder > qty else 0,
                "Warehouse_Location": wh,
                "Unit_Price": u_price,
                "Selling_Price": s_price
            })
        else:
            in_stock_count += 1

        # Expiry status
        if exp_date_obj:
            days_to_expiry = (exp_date_obj - today).days
            if days_to_expiry < 0:
                expired_count += 1
                expiring_items.append({
                    "Product_ID": pid,
                    "Product_Name": name,
                    "Category": cat,
                    "Quantity": qty,
                    "Expiry_Date": r.get("Expiry_Date"),
                    "Days_Left": days_to_expiry,
                    "Status": "Expired",
                    "Warehouse_Location": wh
                })
            elif days_to_expiry <= 60:
                expiring_soon_count += 1
                if days_to_expiry <= 30:
                    expiring_30_count += 1
                expiring_items.append({
                    "Product_ID": pid,
                    "Product_Name": name,
                    "Category": cat,
                    "Quantity": qty,
                    "Expiry_Date": r.get("Expiry_Date"),
                    "Days_Left": days_to_expiry,
                    "Status": "Expiring Soon",
                    "Warehouse_Location": wh
                })

        # Category Breakdown
        if cat not in category_stats:
            category_stats[cat] = {"count": 0, "quantity": 0, "cost_value": 0.0, "sales_value": 0.0, "profit": 0.0}
        category_stats[cat]["count"] += 1
        category_stats[cat]["quantity"] += qty
        category_stats[cat]["cost_value"] += item_cost
        category_stats[cat]["sales_value"] += item_sales
        category_stats[cat]["profit"] += item_profit

        # Supplier Breakdown
        if sup not in supplier_stats:
            supplier_stats[sup] = {"count": 0, "quantity": 0, "spend": 0.0, "sales_value": 0.0, "profit": 0.0}
        supplier_stats[sup]["count"] += 1
        supplier_stats[sup]["quantity"] += qty
        supplier_stats[sup]["spend"] += item_cost
        supplier_stats[sup]["sales_value"] += item_sales
        supplier_stats[sup]["profit"] += item_profit

        # Warehouse Breakdown
        if wh not in warehouse_stats:
            warehouse_stats[wh] = {"count": 0, "quantity": 0, "value": 0.0}
        warehouse_stats[wh]["count"] += 1
        warehouse_stats[wh]["quantity"] += qty
        warehouse_stats[wh]["value"] += item_cost

    # Sort items
    low_stock_items.sort(key=lambda x: x["Quantity"])
    expiring_items.sort(key=lambda x: x["Days_Left"])

    return {
        "rows": rows,
        "columns": columns,
        "total_records": total_records,
        "total_products": total_records,
        "total_categories": len(categories),
        "total_suppliers": len(suppliers),
        "total_warehouses": len(warehouses),
        "total_quantity": total_quantity,
        "total_stock": total_quantity,
        "inventory_value": inventory_cost_value,
        "sales_value": potential_sales_value,
        "profit": gross_profit,
        "profit_margin": profit_margin,
        "low_stock_count": low_stock_count,
        "in_stock_count": in_stock_count,
        "expired_count": expired_count,
        "expiring_soon_count": expiring_soon_count,
        "expiring_30_count": expiring_30_count,
        "categories": sorted(list(categories)),
        "suppliers": sorted(list(suppliers)),
        "warehouses": sorted(list(warehouses)),
        "category_stats": category_stats,
        "supplier_stats": supplier_stats,
        "warehouse_stats": warehouse_stats,
        "low_stock_items": low_stock_items,
        "expiring_items": expiring_items,
        "powerbi_url": POWER_BI_EMBED_URL,
    }

# ============================================================
# TEMPLATE CONTEXT PROCESSOR (Injects Global Data)
# ============================================================
@app.context_processor
def inject_global_data():
    data = get_analytics_data()
    return {
        "global_low_stock": data["low_stock_count"],
        "global_expired": data["expired_count"],
        "global_expiring_soon": data["expiring_soon_count"],
        "global_total_products": data["total_records"],
        "global_total_stock": data["total_quantity"],
        "powerbi_url": POWER_BI_EMBED_URL,
        "now_year": date.today().year
    }

# ============================================================
# WEB PAGE ROUTES (9 MODULES)
# ============================================================

# 1. Home Page (also aliased to /index and /home)
@app.route("/")
@app.route("/home")
@app.route("/index")
def home():
    data = get_analytics_data()
    return render_template("home.html", data=data)

# 2. Inventory Management Page (CRUD + Stock In/Out)
@app.route("/inventory")
def inventory():
    data = get_analytics_data()
    return render_template("inventory.html", data=data)

# 3. Analytics Dashboard Page
@app.route("/dashboard")
def dashboard():
    data = get_analytics_data()
    return render_template("dashboard.html", data=data)

# 4. Supplier Analysis Page
@app.route("/suppliers")
def suppliers():
    data = get_analytics_data()
    return render_template("suppliers.html", data=data)

# 5. Purchase & Warehouse Page
@app.route("/warehouse")
def warehouse():
    data = get_analytics_data()
    return render_template("warehouse.html", data=data)

# 6. Reorder & Expiry Page
@app.route("/reorder-expiry")
def reorder_expiry():
    data = get_analytics_data()
    return render_template("reorder_expiry.html", data=data)

# 7. Reports Page
@app.route("/reports")
def reports():
    data = get_analytics_data()
    return render_template("reports.html", data=data)

# 8. Power BI Report Page
@app.route("/powerbi")
def powerbi():
    data = get_analytics_data()
    return render_template("powerbi.html", data=data)

# 9. About Project Page
@app.route("/about")
def about():
    data = get_analytics_data()
    return render_template("about.html", data=data)

# ============================================================
# API ENDPOINTS (AJAX CRUD & STOCK MANAGEMENT)
# ============================================================

@app.route("/api/products/get/<product_id>", methods=["GET"])
def api_get_product(product_id):
    rows, _ = load_inventory()
    for r in rows:
        if r.get("Product_ID", "").strip().upper() == product_id.strip().upper():
            return jsonify({"success": True, "product": r})
    return jsonify({"success": False, "message": f"Product ID {product_id} not found."}), 404

@app.route("/api/products/add", methods=["POST"])
def api_add_product():
    try:
        rows, _ = load_inventory()
        req_data = request.get_json(silent=True) or request.form.to_dict()

        p_id = req_data.get("Product_ID", "").strip()
        if not p_id:
            p_id = generate_next_product_id(rows)
        else:
            # Check for duplicate
            for r in rows:
                if r.get("Product_ID", "").strip().upper() == p_id.upper():
                    return jsonify({"success": False, "message": f"Product ID '{p_id}' already exists! Please use a unique ID."}), 400

        name = req_data.get("Product_Name", "").strip()
        if not name:
            return jsonify({"success": False, "message": "Product Name is required!"}), 400

        cat = req_data.get("Category", "General").strip() or "General"
        sup = req_data.get("Supplier", "General Supplier").strip() or "General Supplier"
        purch_date = req_data.get("Purchase_Date", "").strip() or date.today().strftime("%Y-%m-%d")
        exp_date = req_data.get("Expiry_Date", "").strip() or date.today().strftime("%Y-%m-%d")
        wh = req_data.get("Warehouse_Location", "A1").strip() or "A1"

        qty = max(0, to_int(req_data.get("Quantity", 0)))
        u_price = max(0.0, to_number(req_data.get("Unit_Price", 0)))
        s_price = max(0.0, to_number(req_data.get("Selling_Price", 0)))
        reorder = max(0, to_int(req_data.get("Reorder_Level", 10)))

        status = "Low Stock" if qty <= reorder else "In Stock"

        new_row = {
            "Product_ID": p_id,
            "Product_Name": name,
            "Category": cat,
            "Supplier": sup,
            "Purchase_Date": purch_date,
            "Quantity": str(qty),
            "Unit_Price": f"{u_price:.2f}" if u_price % 1 != 0 else str(int(u_price)),
            "Selling_Price": f"{s_price:.2f}" if s_price % 1 != 0 else str(int(s_price)),
            "Reorder_Level": str(reorder),
            "Stock_Status": status,
            "Warehouse_Location": wh,
            "Expiry_Date": exp_date,
        }

        # Add to top of list
        rows.insert(0, new_row)
        save_inventory(rows)

        return jsonify({
            "success": True,
            "message": f"Product '{name}' ({p_id}) added successfully!",
            "product": new_row
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Error adding product: {str(e)}"}), 500

@app.route("/api/products/edit/<product_id>", methods=["POST"])
def api_edit_product(product_id):
    try:
        rows, _ = load_inventory()
        req_data = request.get_json(silent=True) or request.form.to_dict()

        target_idx = None
        for idx, r in enumerate(rows):
            if r.get("Product_ID", "").strip().upper() == product_id.strip().upper():
                target_idx = idx
                break

        if target_idx is None:
            return jsonify({"success": False, "message": f"Product ID {product_id} not found."}), 404

        row = rows[target_idx]
        name = req_data.get("Product_Name", row.get("Product_Name")).strip()
        cat = req_data.get("Category", row.get("Category")).strip()
        sup = req_data.get("Supplier", row.get("Supplier")).strip()
        purch_date = req_data.get("Purchase_Date", row.get("Purchase_Date")).strip()
        exp_date = req_data.get("Expiry_Date", row.get("Expiry_Date")).strip()
        wh = req_data.get("Warehouse_Location", row.get("Warehouse_Location")).strip()

        qty = max(0, to_int(req_data.get("Quantity", row.get("Quantity"))))
        u_price = max(0.0, to_number(req_data.get("Unit_Price", row.get("Unit_Price"))))
        s_price = max(0.0, to_number(req_data.get("Selling_Price", row.get("Selling_Price"))))
        reorder = max(0, to_int(req_data.get("Reorder_Level", row.get("Reorder_Level"))))

        status = "Low Stock" if qty <= reorder else "In Stock"

        rows[target_idx] = {
            "Product_ID": product_id,
            "Product_Name": name,
            "Category": cat,
            "Supplier": sup,
            "Purchase_Date": purch_date,
            "Quantity": str(qty),
            "Unit_Price": f"{u_price:.2f}" if u_price % 1 != 0 else str(int(u_price)),
            "Selling_Price": f"{s_price:.2f}" if s_price % 1 != 0 else str(int(s_price)),
            "Reorder_Level": str(reorder),
            "Stock_Status": status,
            "Warehouse_Location": wh,
            "Expiry_Date": exp_date,
        }

        save_inventory(rows)
        return jsonify({
            "success": True,
            "message": f"Product '{name}' ({product_id}) updated successfully!",
            "product": rows[target_idx]
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Error updating product: {str(e)}"}), 500

@app.route("/api/products/delete/<product_id>", methods=["POST"])
def api_delete_product(product_id):
    try:
        rows, _ = load_inventory()
        original_count = len(rows)
        rows = [r for r in rows if r.get("Product_ID", "").strip().upper() != product_id.strip().upper()]

        if len(rows) == original_count:
            return jsonify({"success": False, "message": f"Product ID {product_id} not found."}), 404

        save_inventory(rows)
        return jsonify({"success": True, "message": f"Product {product_id} deleted successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": f"Error deleting product: {str(e)}"}), 500

@app.route("/api/products/stock-in", methods=["POST"])
def api_stock_in():
    try:
        rows, _ = load_inventory()
        req_data = request.get_json(silent=True) or request.form.to_dict()

        product_id = req_data.get("Product_ID", "").strip()
        add_qty = to_int(req_data.get("Quantity", 0))

        if add_qty <= 0:
            return jsonify({"success": False, "message": "Stock In quantity must be greater than 0."}), 400

        target_idx = None
        for idx, r in enumerate(rows):
            if r.get("Product_ID", "").strip().upper() == product_id.upper():
                target_idx = idx
                break

        if target_idx is None:
            return jsonify({"success": False, "message": f"Product ID {product_id} not found."}), 404

        current_qty = to_int(rows[target_idx].get("Quantity", 0))
        reorder = to_int(rows[target_idx].get("Reorder_Level", 0))
        new_qty = current_qty + add_qty

        rows[target_idx]["Quantity"] = str(new_qty)
        rows[target_idx]["Stock_Status"] = "Low Stock" if new_qty <= reorder else "In Stock"

        save_inventory(rows)

        return jsonify({
            "success": True,
            "message": f"Added +{add_qty} units to {rows[target_idx]['Product_Name']} ({product_id}). New stock: {new_qty} units.",
            "product": rows[target_idx]
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Error during Stock In: {str(e)}"}), 500

@app.route("/api/products/stock-out", methods=["POST"])
def api_stock_out():
    try:
        rows, _ = load_inventory()
        req_data = request.get_json(silent=True) or request.form.to_dict()

        product_id = req_data.get("Product_ID", "").strip()
        sub_qty = to_int(req_data.get("Quantity", 0))

        if sub_qty <= 0:
            return jsonify({"success": False, "message": "Stock Out quantity must be greater than 0."}), 400

        target_idx = None
        for idx, r in enumerate(rows):
            if r.get("Product_ID", "").strip().upper() == product_id.upper():
                target_idx = idx
                break

        if target_idx is None:
            return jsonify({"success": False, "message": f"Product ID {product_id} not found."}), 404

        current_qty = to_int(rows[target_idx].get("Quantity", 0))
        reorder = to_int(rows[target_idx].get("Reorder_Level", 0))

        if sub_qty > current_qty:
            return jsonify({
                "success": False,
                "message": f"Cannot dispatch {sub_qty} units! Only {current_qty} units currently available in stock."
            }), 400

        new_qty = current_qty - sub_qty
        rows[target_idx]["Quantity"] = str(new_qty)
        rows[target_idx]["Stock_Status"] = "Low Stock" if new_qty <= reorder else "In Stock"

        save_inventory(rows)

        return jsonify({
            "success": True,
            "message": f"Dispatched -{sub_qty} units of {rows[target_idx]['Product_Name']} ({product_id}). Remaining stock: {new_qty} units.",
            "product": rows[target_idx]
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Error during Stock Out: {str(e)}"}), 500

# ============================================================
# RUN SERVER
# ============================================================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("\n" + "=" * 60)
    print("       STOCKSENSE — INVENTORY MANAGEMENT & ANALYTICS")
    print("=" * 60)
    print(f"Server starting on http://127.0.0.1:{port}\n")
    app.run(host="0.0.0.0", port=port, debug=True)