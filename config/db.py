import os
import pymysql
from flask import current_app, g


def get_connection():
    host = current_app.config.get("MYSQL_HOST", os.getenv("MYSQL_HOST", "127.0.0.1"))
    user = current_app.config.get("MYSQL_USER", os.getenv("MYSQL_USER", "root"))
    password = current_app.config.get("MYSQL_PASSWORD", os.getenv("MYSQL_PASSWORD", ""))
    db = current_app.config.get("MYSQL_DB", os.getenv("MYSQL_DB", "krishi360"))
    port = int(current_app.config.get("MYSQL_PORT", os.getenv("MYSQL_PORT", 3306)))
    return pymysql.connect(host=host, user=user, password=password, database=db, port=port, cursorclass=pymysql.cursors.DictCursor, autocommit=True)


def get_db():
    if "db_conn" not in g:
        g.db_conn = get_connection()
    return g.db_conn


def close_db(_e=None):
    conn = g.pop("db_conn", None)
    if conn is not None:
        conn.close()


def init_db_app(app):
    @app.teardown_appcontext
    def teardown(_e=None):
        close_db()


