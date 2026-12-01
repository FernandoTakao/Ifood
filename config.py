import os
import secrets


SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "ifood_user"),
    "password": os.environ.get("DB_PASSWORD", "ifood_password"),
    "database": os.environ.get("DB_NAME", "ifood"),
}
