import os

from flask import Flask, jsonify, send_from_directory
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from mysql.connector import Error as ErroMySQL

import config
from controllers.alimentoController import buscar_alimentos_controller
from controllers.auth import verificar_token
from controllers.authController import (
    fazer_login,
)
from controllers.restaurantController import (
    buscar_alimentos_do_restaurante,
    buscar_restaurante,
    buscar_restaurante_por_id_controller,
    cadastrar_alimento,
    cadastrar_restaurante,
)
from controllers.validacao import ErroValidacao
from database import init_app
from models.restaurantModel import buscar_restaurante_por_id

app = Flask(__name__)
app.json.ensure_ascii = False
app.config.update(
    SECRET_KEY=config.SECRET_KEY,
    MAX_CONTENT_LENGTH=1024 * 1024,    # corpo da requisição de no máximo 1 MB
)
init_app(app)
limiter = Limiter(get_remote_address, app=app, default_limits=["100 per minute"], storage_uri="memory://")


@app.after_request
def cabecalhos_de_seguranca(resposta):
    resposta.headers["X-Content-Type-Options"] = "nosniff"
    return resposta


# ---------- erros sempre em JSON ----------

@app.errorhandler(ErroValidacao)
def erro_de_validacao(erro):
    corpo = {"erro": erro.mensagem}
    if erro.campos:
        corpo["campos"] = erro.campos
    return jsonify(corpo), 400


@app.errorhandler(ErroMySQL)
def erro_de_banco(_erro):
    return jsonify({"erro": "Não foi possível acessar o banco de dados."}), 503


@app.errorhandler(404)
def nao_encontrado(_erro):
    return jsonify({"erro": "Rota não encontrada"}), 404


@app.errorhandler(405)
def metodo_nao_permitido(_erro):
    return jsonify({"erro": "Método não permitido para esta rota"}), 405


@app.errorhandler(413)
def corpo_grande(_erro):
    return jsonify({"erro": "Requisição grande demais"}), 413


@app.errorhandler(429)
def muitas_requisicoes(_erro):
    return jsonify({"erro": "Muitas requisições. Tente novamente mais tarde."}), 429


# ---------- páginas ----------

@app.route("/")
def pagina_inicial():
    return send_from_directory("static", "index2.html")


# ---------- usuários e login ----------

@app.route("/restaurantes/atual", methods=["GET"])
def restaurantes_atual():
    restaurante = verificar_token()
    if not restaurante:
        return jsonify({"erro": "Token inválido, expirado ou ausente."}), 401
    dados = buscar_restaurante_por_id(restaurante["restaurante_id"])
    if not dados:
        return jsonify({"erro": "Restaurante não encontrado."}), 401
    return jsonify({"logado": True, "id": dados["id"], "nome": dados["nome"]})


@app.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    return fazer_login()


# ---------- restaurantes ----------

@app.route("/restaurantes", methods=["GET"])
def restaurantes():
    return buscar_restaurante()


@app.route("/restaurantes", methods=["POST"])
@limiter.limit("10 per minute")
def restaurantes_criar():
    return cadastrar_restaurante()


@app.route("/restaurantes/<int:id_restaurante>", methods=["GET"])
def restaurante_por_id(id_restaurante):
    return buscar_restaurante_por_id_controller(id_restaurante)


# ---------- alimentos ----------

@app.route("/restaurantes/<int:id_restaurante>/alimentos", methods=["GET"])
def alimentos_do_restaurante(id_restaurante):
    return buscar_alimentos_do_restaurante(id_restaurante)


@app.route("/restaurantes/<int:id_restaurante>/alimentos", methods=["POST"])
def alimentos_criar(id_restaurante):
    restaurante = verificar_token()
    if not restaurante:
        return jsonify({"erro": "Token inválido, expirado ou ausente."}), 401
    if restaurante["restaurante_id"] != id_restaurante:
        return jsonify({"erro": "Você só pode cadastrar alimentos no seu restaurante."}), 403
    return cadastrar_alimento(id_restaurante)


@app.route("/alimentos", methods=["GET"])
def alimentos():
    return buscar_alimentos_controller()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
