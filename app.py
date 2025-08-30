from flask import Flask, render_template, session, redirect, url_for
from datetime import timedelta

# Local imports
from config.db import init_db_app
from auth.routes import auth_bp
from modules.equipment_rental import equipment_bp
from modules.advisory import advisory_bp
from modules.crop_monitoring import crop_bp
from modules.marketplace import marketplace_bp
from modules.storage import storage_bp
from modules.logistics import logistics_bp
from utils.access import login_required
from werkzeug.security import generate_password_hash


def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")

    # Configure secret key and session
    app.config["SECRET_KEY"] = "change-this-secret-key"
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=8)

    # Database config (override via environment variables if needed)
    app.config.setdefault("MYSQL_HOST", "127.0.0.1")
    app.config.setdefault("MYSQL_USER", "root")
    app.config.setdefault("MYSQL_PASSWORD", "")
    app.config.setdefault("MYSQL_DB", "krishi360")
    app.config.setdefault("MYSQL_PORT", 3306)

    # Initialize database helper
    init_db_app(app)

    # Ensure an admin account exists (first run convenience)
    def ensure_admin_user():
        try:
            from config.db import get_db
            conn = get_db()
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM users WHERE role='admin' LIMIT 1")
                row = cur.fetchone()
                if not row:
                    cur.execute(
                        "INSERT INTO users (full_name, email, password_hash, role) VALUES (%s,%s,%s,%s)",
                        (
                            "Administrator",
                            "admin@krishi360.com",
                            generate_password_hash("Admin@123"),
                            "admin",
                        ),
                    )
        except Exception:
            # If DB not ready yet, skip silently
            pass

    ensure_admin_user()

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(equipment_bp, url_prefix="/equipment")
    app.register_blueprint(advisory_bp, url_prefix="/advisory")
    app.register_blueprint(crop_bp, url_prefix="/crop")
    app.register_blueprint(marketplace_bp, url_prefix="/marketplace")
    app.register_blueprint(storage_bp, url_prefix="/storage")
    app.register_blueprint(logistics_bp, url_prefix="/logistics")

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/dashboard")
    @login_required
    def dashboard():
        # Aggregate simple counts for charts
        from config.db import get_db
        role = session.get("role")
        user_id = session.get("user_id")
        metrics = {
            "equipment": 0,
            "advisory_open": 0,
            "crops": 0,
            "products": 0,
            "storage_available": 0,
            "transport_requests": 0,
        }
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS c FROM equipment_rental")
            metrics["equipment"] = cur.fetchone()["c"]
            cur.execute("SELECT COUNT(*) AS c FROM advisory WHERE status='open'")
            metrics["advisory_open"] = cur.fetchone()["c"]
            if role == "farmer":
                cur.execute("SELECT COUNT(*) AS c FROM crop_monitoring WHERE farmer_id=%s", (user_id,))
            else:
                cur.execute("SELECT COUNT(*) AS c FROM crop_monitoring")
            metrics["crops"] = cur.fetchone()["c"]
            cur.execute("SELECT COUNT(*) AS c FROM marketplace")
            metrics["products"] = cur.fetchone()["c"]
            cur.execute("SELECT COALESCE(SUM(available_capacity),0) AS s FROM storage")
            metrics["storage_available"] = int(cur.fetchone()["s"] or 0)
            if role == "admin":
                cur.execute("SELECT COUNT(*) AS c FROM logistics")
            else:
                cur.execute("SELECT COUNT(*) AS c FROM logistics WHERE farmer_id=%s", (user_id,))
            metrics["transport_requests"] = cur.fetchone()["c"]
        return render_template("dashboard.html", metrics=metrics)

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)


