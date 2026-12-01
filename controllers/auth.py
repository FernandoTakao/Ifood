import jwt
from flask import current_app, request


def verificar_token():
    autorizacao = request.headers.get("Authorization", "")
    if not autorizacao.startswith("Bearer "):
        return None
    try:
        dados = jwt.decode(autorizacao[7:], current_app.config["SECRET_KEY"],
                           algorithms=["HS256"], options={"require": ["exp", "restaurante_id"]})
        if type(dados["restaurante_id"]) is int and dados["restaurante_id"] > 0:
            return dados
    except jwt.InvalidTokenError:
        pass
    return None
