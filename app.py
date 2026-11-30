import os

from flask import Flask, jsonify, send_from_directory
from mysql.connector import Error as ErroMySQL

import config
from controllers.alimentoController import buscar_alimentos_controller
from controllers.auth import login_required
from controllers.authController import (
    cadastrar_usuario,
    fazer_login,
    fazer_logout,
    usuario_atual,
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

app = Flask(__name__)
app.json.ensure_ascii = False
app.config.update(
    SECRET_KEY=config.SECRET_KEY,
    SESSION_COOKIE_HTTPONLY=True,      # o JavaScript não consegue ler o cookie
    SESSION_COOKIE_SAMESITE="Lax",     # o cookie não vai em requisições de outros sites
    MAX_CONTENT_LENGTH=1024 * 1024,    # corpo da requisição de no máximo 1 MB
)
init_app(app)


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


# ---------- páginas ----------

@app.route("/")
def pagina_inicial():
    return send_from_directory("static", "index2.html")


# ---------- usuários e login ----------

@app.route("/usuarios", methods=["POST"])
def usuarios_cadastro():
    return cadastrar_usuario()


@app.route("/usuarios/atual", methods=["GET"])
def usuarios_atual():
    return usuario_atual()


@app.route("/login", methods=["POST"])
def login():
    return fazer_login()


@app.route("/logout", methods=["POST"])
def logout():
    return fazer_logout()


# ---------- restaurantes ----------

@app.route("/restaurantes", methods=["GET"])
def restaurantes():
    return buscar_restaurante()


@app.route("/restaurantes", methods=["POST"])
@login_required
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
@login_required
def alimentos_criar(id_restaurante):
    return cadastrar_alimento(id_restaurante)


@app.route("/alimentos", methods=["GET"])
def alimentos():
    return buscar_alimentos_controller()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
