from flask import Blueprint, render_template, request, redirect, url_for, flash, session, send_file
from config.db import get_db
from utils.access import login_required
import io, csv


marketplace_bp = Blueprint("marketplace", __name__)


@marketplace_bp.route("/")
@login_required
def list_products():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM marketplace ORDER BY created_at DESC")
        products = cur.fetchall()
    return render_template("marketplace/list.html", products=products)


@marketplace_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_product():
    if request.method == "POST":
        seller_id = session.get("user_id")
        product_name = request.form.get("product_name")
        category = request.form.get("category")
        price = request.form.get("price")
        stock = request.form.get("stock")
        description = request.form.get("description")
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO marketplace (seller_id, product_name, category, price, stock, description) VALUES (%s,%s,%s,%s,%s,%s)",
                (seller_id, product_name, category, price, stock, description),
            )
        flash("Product added.", "success")
        return redirect(url_for("marketplace.list_products"))
    return render_template("marketplace/add.html")


@marketplace_bp.route("/buy/<int:product_id>", methods=["POST"])
@login_required
def buy_product(product_id: int):
    buyer_id = session.get("user_id")
    quantity = int(request.form.get("quantity", 1))
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT stock, price FROM marketplace WHERE product_id=%s", (product_id,))
        product = cur.fetchone()
        if not product or product["stock"] < quantity:
            flash("Insufficient stock.", "error")
            return redirect(url_for("marketplace.list_products"))
        total = float(product["price"]) * quantity
        cur.execute("UPDATE marketplace SET stock=stock-%s WHERE product_id=%s", (quantity, product_id))
        cur.execute("INSERT INTO marketplace_transactions (product_id, buyer_id, quantity, total_amount) VALUES (%s,%s,%s,%s)", (product_id, buyer_id, quantity, total))
    flash("Purchase successful.", "success")
    return redirect(url_for("marketplace.list_products"))


@marketplace_bp.route("/report")
@login_required
def download_report():
    # Only traders and admins should download detailed marketplace report
    if session.get("role") not in ("trader", "admin"):
        return redirect(url_for("marketplace.list_products"))
    conn = get_db()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["product_id", "seller_id", "product_name", "category", "price", "stock", "description", "created_at"])
    with conn.cursor() as cur:
        cur.execute("SELECT product_id, seller_id, product_name, category, price, stock, description, created_at FROM marketplace ORDER BY created_at DESC")
        for row in cur.fetchall():
            writer.writerow([row.get("product_id"), row.get("seller_id"), row.get("product_name"), row.get("category"), row.get("price"), row.get("stock"), (row.get("description") or "").replace('\n',' ').strip(), row.get("created_at")])
    # Append transactions
    writer.writerow([])
    writer.writerow(["Transactions"])
    writer.writerow(["txn_id", "product_id", "buyer_id", "quantity", "total_amount", "created_at"])
    with conn.cursor() as cur:
        cur.execute("SELECT txn_id, product_id, buyer_id, quantity, total_amount, created_at FROM marketplace_transactions ORDER BY created_at DESC")
        for row in cur.fetchall():
            writer.writerow([row.get("txn_id"), row.get("product_id"), row.get("buyer_id"), row.get("quantity"), row.get("total_amount"), row.get("created_at")])
    mem = io.BytesIO(output.getvalue().encode("utf-8"))
    mem.seek(0)
    return send_file(mem, as_attachment=True, download_name="marketplace_report.csv", mimetype="text/csv")


