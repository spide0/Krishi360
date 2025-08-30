from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from config.db import get_db
from utils.access import login_required


crop_bp = Blueprint("crop", __name__)


@crop_bp.route("/")
@login_required
def list_entries():
    user_id = session.get("user_id")
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM crop_monitoring WHERE farmer_id=%s ORDER BY date DESC, created_at DESC", (user_id,))
        rows = cur.fetchall()
    return render_template("crop/list.html", rows=rows)


@crop_bp.route("/log", methods=["GET", "POST"])
@login_required
def log_entry():
    if request.method == "POST":
        farmer_id = session.get("user_id")
        crop_name = request.form.get("crop_name")
        stage = request.form.get("stage")
        date = request.form.get("date")
        notes = request.form.get("notes")
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO crop_monitoring (farmer_id, crop_name, stage, date, notes) VALUES (%s,%s,%s,%s,%s)",
                (farmer_id, crop_name, stage, date, notes),
            )
        flash("Crop entry logged.", "success")
        return redirect(url_for("crop.list_entries"))
    return render_template("crop/log.html")


