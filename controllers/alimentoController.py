from flask import jsonify, request

from models.alimentoModel import buscar_alimentos
from controllers.pagination import metadados_paginacao, obter_paginacao


def buscar_alimentos_controller():
    nome = request.args.get("nome", "").strip()
    try:
        pagina, itens_por_pagina = obter_paginacao()
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    alimentos, total = buscar_alimentos(nome, pagina, itens_por_pagina)

    return jsonify({
        **metadados_paginacao(total, pagina, itens_por_pagina),
        "alimentos": alimentos
    })
