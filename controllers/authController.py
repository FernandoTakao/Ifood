from datetime import datetime, timedelta, timezone

import jwt
import bcrypt
from flask import current_app, jsonify

from controllers.validacao import ler_json
from models.restaurantModel import buscar_restaurante_por_email


def fazer_login():
    dados = ler_json()
    email = dados.get("email")
    senha = dados.get("senha")

    restaurante = None
    if isinstance(email, str) and isinstance(senha, str):
        restaurante = buscar_restaurante_por_email(email.strip().lower())

    # a mesma mensagem para e-mail ou senha errados, para não revelar quais e-mails existem
    if not restaurante or len(senha.encode("utf-8")) > 72:
        return jsonify({"erro": "E-mail ou senha incorretos."}), 401
    try:
        senha_correta = bcrypt.checkpw(senha.encode("utf-8"), restaurante["senha_hash"].encode("utf-8"))
    except ValueError:
        senha_correta = False
    if not senha_correta:
        return jsonify({"erro": "E-mail ou senha incorretos."}), 401

    token = jwt.encode({
        "restaurante_id": restaurante["id"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }, current_app.config["SECRET_KEY"], algorithm="HS256")
    return jsonify({"token": token})
