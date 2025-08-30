from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from config.db import get_db
from utils.access import login_required, role_required


equipment_bp = Blueprint("equipment", __name__)


@equipment_bp.route("/")
@login_required
def list_equipment():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT e.id, e.equipment_name, e.type, e.price_per_day, e.availability, u.full_name as owner_name FROM equipment_rental e JOIN users u ON e.owner_id = u.id ORDER BY e.id DESC")
        items = cur.fetchall()
    return render_template("equipment/list.html", items=items)


@equipment_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_equipment():
    if request.method == "POST":
        equipment_name = request.form.get("equipment_name")
        type_ = request.form.get("type")
        price_per_day = request.form.get("price_per_day")
        availability = request.form.get("availability", "available")
        owner_id = session.get("user_id")
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO equipment_rental (equipment_name, type, price_per_day, availability, owner_id) VALUES (%s, %s, %s, %s, %s)",
                (equipment_name, type_, price_per_day, availability, owner_id),
            )
        flash("Equipment added.", "success")
        return redirect(url_for("equipment.list_equipment"))
    return render_template("equipment/add.html")


@equipment_bp.route("/book/<int:item_id>", methods=["POST"])
@login_required
def book_equipment(item_id: int):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT availability FROM equipment_rental WHERE id=%s", (item_id,))
        item = cur.fetchone()
        if not item:
            flash("Item not found.", "error")
            return redirect(url_for("equipment.list_equipment"))
        if item["availability"] != "available":
            flash("Item not available.", "error")
            return redirect(url_for("equipment.list_equipment"))
        cur.execute("UPDATE equipment_rental SET availability='booked' WHERE id=%s", (item_id,))
    flash("Equipment booked successfully.", "success")
    return redirect(url_for("equipment.list_equipment"))


