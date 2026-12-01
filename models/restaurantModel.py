from database import get_connection


def listar_restaurantes(nome, pagina, itens_por_pagina):
    conexao = get_connection()
    cursor = conexao.cursor(dictionary=True)
    filtro = f"%{nome}%"
    offset = (pagina - 1) * itens_por_pagina
    try:
        cursor.execute(
            "SELECT COUNT(*) AS total FROM restaurantes WHERE nome LIKE %s",
            (filtro,),
        )
        total = cursor.fetchone()["total"]
        query = """
            SELECT id, nome, descricao, categoria, imagem
            FROM restaurantes
            WHERE nome LIKE %s
            ORDER BY nome
            LIMIT %s OFFSET %s
        """
        cursor.execute(query, (filtro, itens_por_pagina, offset))
        return cursor.fetchall(), total
    finally:
        cursor.close()


def buscar_restaurante_por_id(id_restaurante):
    conexao = get_connection()
    cursor = conexao.cursor(dictionary=True)
    query = """
        SELECT id, nome, descricao, categoria, imagem
        FROM restaurantes
        WHERE id = %s
    """
    try:
        cursor.execute(query, (id_restaurante,))
        return cursor.fetchone()
    finally:
        cursor.close()


def buscar_restaurante_por_email(email):
    cursor = get_connection().cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, nome, senha_hash FROM restaurantes WHERE email = %s", (email,))
        return cursor.fetchone()
    finally:
        cursor.close()


def criar_restaurante(nome, descricao, categoria, imagem, email, senha_hash):
    conexao = get_connection()
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO restaurantes (nome, descricao, categoria, imagem, email, senha_hash) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (nome, descricao, categoria, imagem, email, senha_hash),
        )
        conexao.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
