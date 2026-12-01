import re
from decimal import Decimal, InvalidOperation

from flask import request

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ErroValidacao(Exception):
    def __init__(self, mensagem, campos=None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.campos = campos or {}


def ler_json():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        raise ErroValidacao("Envie os dados em formato JSON.")
    return dados


def _texto(valor):
    return valor.strip() if isinstance(valor, str) else ""


def _lancar_se_houver(erros):
    if erros:
        raise ErroValidacao("Dados inválidos.", erros)


def _imagem_valida(imagem):
    return imagem.startswith(("http://", "https://"))


def validar_restaurante(dados):
    nome = _texto(dados.get("nome"))
    descricao = _texto(dados.get("descricao"))
    categoria = _texto(dados.get("categoria"))
    imagem = _texto(dados.get("imagem"))
    email = _texto(dados.get("email")).lower()
    senha = dados.get("senha")
    erros = {}

    if not 2 <= len(nome) <= 150:
        erros["nome"] = "O nome deve ter de 2 a 150 caracteres."
    if len(email) > 150 or not EMAIL.match(email):
        erros["email"] = "Informe um e-mail válido."
    if not isinstance(senha, str) or len(senha) < 8 or len(senha.encode("utf-8")) > 72:
        erros["senha"] = "A senha deve ter pelo menos 8 caracteres e no máximo 72 bytes."
    if len(descricao) > 1000:
        erros["descricao"] = "A descrição pode ter no máximo 1000 caracteres."
    if len(categoria) > 100:
        erros["categoria"] = "A categoria pode ter no máximo 100 caracteres."
    if imagem and (len(imagem) > 500 or not _imagem_valida(imagem)):
        erros["imagem"] = "A imagem deve ser um link http(s) de até 500 caracteres."

    _lancar_se_houver(erros)
    return {
        "nome": nome,
        "descricao": descricao or None,
        "categoria": categoria or None,
        "imagem": imagem or None,
        "email": email,
        "senha": senha,
    }


def validar_alimento(dados):
    nome = _texto(dados.get("nome"))
    descricao = _texto(dados.get("descricao"))
    imagem = _texto(dados.get("imagem"))
    erros = {}

    if not 2 <= len(nome) <= 150:
        erros["nome"] = "O nome deve ter de 2 a 150 caracteres."
    if len(descricao) > 1000:
        erros["descricao"] = "A descrição pode ter no máximo 1000 caracteres."
    if imagem and (len(imagem) > 500 or not _imagem_valida(imagem)):
        erros["imagem"] = "A imagem deve ser um link http(s) de até 500 caracteres."

    preco = None
    try:
        preco = Decimal(str(dados.get("preco"))).quantize(Decimal("0.01"))
        if not preco.is_finite() or not 0 < preco <= Decimal("99999999.99"):
            raise InvalidOperation
    except InvalidOperation:
        erros["preco"] = "O preço deve ser um número maior que zero."

    _lancar_se_houver(erros)
    return {
        "nome": nome,
        "descricao": descricao or None,
        "preco": preco,
        "imagem": imagem or None,
    }
