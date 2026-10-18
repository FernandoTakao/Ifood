import math

from flask import request


ITENS_POR_PAGINA_PADRAO = 6
MAX_ITENS_POR_PAGINA = 100


def obter_paginacao():
    pagina_param = request.args.get("page", "1")
    itens_por_pagina_param = request.args.get(
        "per_page", str(ITENS_POR_PAGINA_PADRAO)
    )

    try:
        pagina = int(pagina_param)
    except (TypeError, ValueError):
        raise ValueError(
            "O parâmetro 'page' deve ser um número inteiro maior que zero."
        ) from None

    try:
        itens_por_pagina = int(itens_por_pagina_param)
    except (TypeError, ValueError):
        raise ValueError(
            f"O parâmetro 'per_page' deve ser um número inteiro entre 1 e {MAX_ITENS_POR_PAGINA}."
        ) from None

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
