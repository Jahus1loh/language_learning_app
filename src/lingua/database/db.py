import mysql.connector
from flask import current_app, g

from src.lingua.database.read_queries import read_query


def get_db():
    if "db" not in g:
        db_config = current_app.config["DB_CONFIG"]
        g.db = mysql.connector.connect(**db_config)

    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    app.teardown_appcontext(close_db)


def fetch_all(query_name, params):
    with get_db().cursor(prepared=True, dictionary=True) as cursor:
        cursor.execute(read_query(query_name), params)
        return cursor.fetchall()


def execute(query_name, params):
    """Run a statement and return how many rows it changed."""
    with get_db().cursor(prepared=True) as cursor:
        cursor.execute(read_query(query_name), params)
        changed = cursor.rowcount
    get_db().commit()
    return changed


def insert(query_name, params):
    """Run an INSERT and return the new row's id."""
    with get_db().cursor(prepared=True) as cursor:
        cursor.execute(read_query(query_name), params)
        row_id = cursor.lastrowid
    get_db().commit()
    return row_id
