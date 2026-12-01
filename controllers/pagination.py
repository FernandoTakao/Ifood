import math

from flask import request


ITENS_POR_PAGINA_PADRAO = 6
MAX_ITENS_POR_PAGINA = 100


def obter_paginacao():
    try:
        pagina = int(request.args.get("page", "1"))
    except ValueError:
        pagina = 0
    try:
        itens_por_pagina = int(request.args.get("per_page", str(ITENS_POR_PAGINA_PADRAO)))
    except ValueError:
        itens_por_pagina = 0

    if pagina < 1:
        raise ValueError("O parâmetro 'page' deve ser um número inteiro maior que zero.")
    if not 1 <= itens_por_pagina <= MAX_ITENS_POR_PAGINA:
        raise ValueError(
            f"O parâmetro 'per_page' deve ser um número inteiro entre 1 e {MAX_ITENS_POR_PAGINA}."
        )

    return pagina, itens_por_pagina


def metadados_paginacao(total, pagina, itens_por_pagina):
    return {
        "total": total,
        "page": pagina,
        "per_page": itens_por_pagina,
        "total_pages": math.ceil(total / itens_por_pagina),
    }
