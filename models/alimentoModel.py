from database import get_connection


def buscar_alimentos(nome, pagina, itens_por_pagina):
    conexao = get_connection()
    cursor = conexao.cursor(dictionary=True)

    filtro = f"%{nome}%"
    offset = (pagina - 1) * itens_por_pagina
    try:
        cursor.execute(
            "SELECT COUNT(*) AS total FROM alimentos WHERE nome LIKE %s",
            (filtro,),
        )
        total = cursor.fetchone()["total"]
        query = """
            SELECT id, restaurante_id, nome, descricao, preco, imagem
            FROM alimentos
            WHERE nome LIKE %s
            ORDER BY nome
            LIMIT %s OFFSET %s
        """
        cursor.execute(query, (filtro, itens_por_pagina, offset))
        return cursor.fetchall(), total
    finally:
        cursor.close()

def listar_alimentos_por_restaurante(id_restaurante, pagina, itens_por_pagina):
    conexao = get_connection()
    cursor = conexao.cursor(dictionary=True)

    offset = (pagina - 1) * itens_por_pagina
    try:
        cursor.execute(
            "SELECT COUNT(*) AS total FROM alimentos WHERE restaurante_id = %s",
            (id_restaurante,),
        )
        total = cursor.fetchone()["total"]
        query = """
            SELECT id, restaurante_id, nome, descricao, preco, imagem
            FROM alimentos
            WHERE restaurante_id = %s
            ORDER BY nome
            LIMIT %s OFFSET %s
        """
        cursor.execute(query, (id_restaurante, itens_por_pagina, offset))
        return cursor.fetchall(), total
    finally:
        cursor.close()
