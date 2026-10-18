import mysql.connector
from flask import g
from mysql.connector import Error


def get_connection():
    if "db" in g:
        return g.db

    try:
        connection = mysql.connector.connect(
            host="localhost",
            port=3306,
            user="ifood_user",
            password="ifood_password",
            database="ifood"
        )

        if connection.is_connected():
            g.db = connection
            return connection

    except Error as e:
        print(f"Erro ao conectar ao MySQL: {e}")

    return None


def close_connection(_exception=None):
    connection = g.pop("db", None)

    if connection is not None and connection.is_connected():
        connection.close()


def init_app(app):
    app.teardown_appcontext(close_connection)
