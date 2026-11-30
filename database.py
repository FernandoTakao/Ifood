import mysql.connector
from flask import g

from config import DB_CONFIG


def get_connection():
    # Uma conexão por requisição; fechada no final por close_connection
    if "db" not in g:
        g.db = mysql.connector.connect(**DB_CONFIG)
    return g.db


def close_connection(_exception=None):
    connection = g.pop("db", None)

    if connection is not None and connection.is_connected():
        connection.close()


def init_app(app):
    app.teardown_appcontext(close_connection)
