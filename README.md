# Krishi360 – One Stop for Everything Agriculture

A Flask + MySQL app designed to run with XAMPP/MySQL.

## Setup (Windows + XAMPP)

1. Start Apache and MySQL in XAMPP Control Panel.
2. Open phpMyAdmin → Import `schema.sql`, or run it via MySQL client:
   - Create DB `krishi360` and required tables.
3. Python environment:
   - Install Python 3.10+
   - In project folder: `pip install -r requirements.txt`
4. Configure DB if needed in `app.py` (MYSQL_HOST/USER/PASSWORD/DB/PORT) or environment variables.
5. Run the app: `python app.py`
6. Open http://127.0.0.1:5000/

## Default Roles
- farmer, consultant, trader, admin (select during signup)

## Structure
- `app.py` – Flask app and blueprint registration
- `config/db.py` – MySQL connection helpers (PyMySQL)
- `utils/access.py` – login_required, role_required
- `auth/` – signup, login, logout
- `modules/` – equipment, advisory, crop, marketplace, storage, logistics
- `templates/` – HTML pages
- `static/style.css` – theme
- `schema.sql` – database schema

## Notes
- Passwords are hashed using `generate_password_hash`.
- Update `SECRET_KEY` in `app.py`.

