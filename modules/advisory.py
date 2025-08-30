from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from config.db import get_db
from utils.access import login_required, role_required


advisory_bp = Blueprint("advisory", __name__)


@advisory_bp.route("/")
@login_required
def list_requests():
    conn = get_db()
    role = session.get("role")
    user_id = session.get("user_id")
    with conn.cursor() as cur:
        if role == "consultant" or role == "admin":
            cur.execute("SELECT * FROM advisory ORDER BY created_at DESC")
        else:
            cur.execute("SELECT * FROM advisory WHERE farmer_id=%s ORDER BY created_at DESC", (user_id,))
        rows = cur.fetchall()
    return render_template("advisory/list.html", rows=rows)


@advisory_bp.route("/submit", methods=["GET", "POST"])
@login_required
@role_required("farmer", "admin")
def submit_request():
    if request.method == "POST":
        farmer_id = session.get("user_id")
        crop_type = request.form.get("crop_type")
        problem_description = request.form.get("problem_description")
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO advisory (farmer_id, crop_type, problem_description, status) VALUES (%s, %s, %s, 'open')",
                (farmer_id, crop_type, problem_description),
            )
        flash("Advisory request submitted.", "success")
        return redirect(url_for("advisory.list_requests"))
    return render_template("advisory/submit.html")


@advisory_bp.route("/reply/<int:request_id>", methods=["POST"])
@login_required
@role_required("consultant", "admin")
def reply_request(request_id: int):
    expert_reply = request.form.get("expert_reply")
    status = request.form.get("status", "answered")
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("UPDATE advisory SET expert_reply=%s, status=%s WHERE request_id=%s", (expert_reply, status, request_id))
    flash("Response saved.", "success")
    return redirect(url_for("advisory.list_requests"))


