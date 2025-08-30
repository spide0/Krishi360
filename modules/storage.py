from flask import Blueprint, render_template, request, redirect, url_for, flash
from config.db import get_db
from utils.access import login_required


storage_bp = Blueprint("storage", __name__)


@storage_bp.route("/")
@login_required
def list_facilities():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM storage ORDER BY created_at DESC")
        rows = cur.fetchall()
    return render_template("storage/list.html", rows=rows)


@storage_bp.route("/list", methods=["GET", "POST"])
@login_required
def list_storage():
    if request.method == "POST":
        facility_name = request.form.get("facility_name")
        capacity = int(request.form.get("capacity", 0))
        available_capacity = int(request.form.get("available_capacity", capacity))
        price_per_unit = request.form.get("price_per_unit")
        location = request.form.get("location")
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO storage (facility_name, capacity, available_capacity, price_per_unit, location) VALUES (%s,%s,%s,%s,%s)",
                (facility_name, capacity, available_capacity, price_per_unit, location),
            )
        flash("Storage facility listed.", "success")
        return redirect(url_for("storage.list_facilities"))
    return render_template("storage/list_storage.html")


@storage_bp.route("/book/<int:storage_id>", methods=["POST"])
@login_required
def book_storage(storage_id: int):
    units = int(request.form.get("units", 0))
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT available_capacity FROM storage WHERE storage_id=%s", (storage_id,))
        row = cur.fetchone()
        if not row or row["available_capacity"] < units:
            flash("Insufficient availability.", "error")
            return redirect(url_for("storage.list_facilities"))
        cur.execute("UPDATE storage SET available_capacity = available_capacity - %s WHERE storage_id=%s", (units, storage_id))
    flash("Storage booked.", "success")
    return redirect(url_for("storage.list_facilities"))


