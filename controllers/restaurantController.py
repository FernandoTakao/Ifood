from flask import jsonify

from models.alimentoModel import listar_alimentos_por_restaurante
from models.restaurantModel import (
    buscar_restaurante_por_id,
    listar_restaurantes,
)
from controllers.pagination import metadados_paginacao, obter_paginacao


def buscar_restaurante(nome=""):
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
