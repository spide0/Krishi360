from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from config.db import get_db
from utils.access import login_required


logistics_bp = Blueprint("logistics", __name__)


@logistics_bp.route("/")
@login_required
def list_transports():
    user_id = session.get("user_id")
    role = session.get("role")
    conn = get_db()
    with conn.cursor() as cur:
        if role == "admin":
            cur.execute("SELECT * FROM logistics ORDER BY created_at DESC")
        else:
            cur.execute("SELECT * FROM logistics WHERE farmer_id=%s ORDER BY created_at DESC", (user_id,))
        rows = cur.fetchall()
    return render_template("logistics/list.html", rows=rows)


@logistics_bp.route("/request", methods=["GET", "POST"])
@login_required
def request_transport():
    if request.method == "POST":
        farmer_id = session.get("user_id")
        pickup_location = request.form.get("pickup_location")
        drop_location = request.form.get("drop_location")
        vehicle_type = request.form.get("vehicle_type")
        cost = request.form.get("cost")
        status = "requested"
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO logistics (farmer_id, pickup_location, drop_location, vehicle_type, cost, status) VALUES (%s,%s,%s,%s,%s,%s)",
                (farmer_id, pickup_location, drop_location, vehicle_type, cost, status),
            )
        flash("Transport requested.", "success")
        return redirect(url_for("logistics.list_transports"))
    return render_template("logistics/request.html")


