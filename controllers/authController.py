import bcrypt
from flask import jsonify
from flask_jwt_extended import create_access_token
from pydantic import ValidationError

from controllers.validacao import DadosLogin, ler_json
from models.restaurantModel import buscar_restaurante_por_email


def fazer_login():
    try:
        dados = DadosLogin.model_validate(ler_json())
    except ValidationError:
        return jsonify({"erro": "E-mail ou senha incorretos."}), 401

    senha = dados.senha
    restaurante = buscar_restaurante_por_email(dados.email)

    # a mesma mensagem para e-mail ou senha errados, para não revelar quais e-mails existem
    if not restaurante or len(senha.encode("utf-8")) > 72:
        return jsonify({"erro": "E-mail ou senha incorretos."}), 401
    try:
        senha_correta = bcrypt.checkpw(senha.encode("utf-8"), restaurante["senha_hash"].encode("utf-8"))
    except ValueError:
        senha_correta = False
    if not senha_correta:
        return jsonify({"erro": "E-mail ou senha incorretos."}), 401

    token = create_access_token(identity=str(restaurante["id"]))
    return jsonify({"token": token})
