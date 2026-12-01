from flask import jsonify, request
import bcrypt
from mysql.connector import IntegrityError

from models.alimentoModel import (
    buscar_alimento_por_id,
    criar_alimento,
    listar_alimentos_por_restaurante,
)
from models.restaurantModel import (
    buscar_restaurante_por_id,
    criar_restaurante,
    listar_restaurantes,
)
from controllers.pagination import metadados_paginacao, obter_paginacao
from controllers.validacao import ler_json, validar_alimento, validar_restaurante


def buscar_restaurante():
    nome = request.args.get("nome", "").strip()
    try:
        pagina, itens_por_pagina = obter_paginacao()
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    restaurantes, total = listar_restaurantes(nome, pagina, itens_por_pagina)

    return jsonify({
        **metadados_paginacao(total, pagina, itens_por_pagina),
        "restaurantes": restaurantes,
    })


def buscar_restaurante_por_id_controller(id_restaurante):
    restaurante = buscar_restaurante_por_id(id_restaurante)
    if not restaurante:
        return jsonify({"erro": "Restaurante não encontrado"}), 404

    return jsonify(restaurante)


def buscar_alimentos_do_restaurante(id_restaurante):
    restaurante = buscar_restaurante_por_id(id_restaurante)
    if not restaurante:
        return jsonify({"erro": "Restaurante não encontrado"}), 404

    try:
        pagina, itens_por_pagina = obter_paginacao()
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    alimentos, total = listar_alimentos_por_restaurante(
        id_restaurante, pagina, itens_por_pagina
    )

    return jsonify({
        **metadados_paginacao(total, pagina, itens_por_pagina),
        "alimentos": alimentos,
    })


def cadastrar_restaurante():
    dados = validar_restaurante(ler_json())
    try:
        id_restaurante = criar_restaurante(
            dados["nome"], dados["descricao"], dados["categoria"], dados["imagem"],
            dados["email"], bcrypt.hashpw(dados["senha"].encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        )
    except IntegrityError:
        return jsonify({"erro": "Este e-mail já está cadastrado."}), 409
    return jsonify(buscar_restaurante_por_id(id_restaurante)), 201


def cadastrar_alimento(id_restaurante):
    if not buscar_restaurante_por_id(id_restaurante):
        return jsonify({"erro": "Restaurante não encontrado"}), 404

    dados = validar_alimento(ler_json())
    id_alimento = criar_alimento(
        id_restaurante, dados["nome"], dados["descricao"], dados["preco"], dados["imagem"]
    )
    return jsonify(buscar_alimento_por_id(id_alimento)), 201
