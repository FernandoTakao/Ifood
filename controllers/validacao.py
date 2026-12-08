from decimal import Decimal, InvalidOperation
from typing import Annotated

from flask import request
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError, field_validator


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


class DadosLogin(BaseModel):
    email: str
    senha: str

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, email):
        return email.strip().lower()


class DadosRestaurante(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=2, max_length=150)
    email: str = Field(max_length=150, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    senha: Annotated[str, StringConstraints(strip_whitespace=False, min_length=8)]
    descricao: str | None = Field(default=None, max_length=1000)
    categoria: str | None = Field(default=None, max_length=100)
    imagem: str | None = Field(default=None, max_length=500)

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, email):
        return email.lower()

    @field_validator("senha")
    @classmethod
    def validar_senha(cls, senha):
        if len(senha.encode("utf-8")) > 72:
            raise ValueError("A senha deve ter no máximo 72 bytes.")
        return senha

    @field_validator("descricao", "categoria", "imagem")
    @classmethod
    def campo_opcional(cls, valor):
        return valor or None

    @field_validator("imagem")
    @classmethod
    def validar_imagem(cls, imagem):
        if imagem and not imagem.startswith(("http://", "https://")):
            raise ValueError("A imagem deve ser um link http ou https.")
        return imagem


class DadosAlimento(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=2, max_length=150)
    descricao: str | None = Field(default=None, max_length=1000)
    preco: Annotated[Decimal, Field(gt=0, le=Decimal("99999999.99"), allow_inf_nan=False)]
    imagem: str | None = Field(default=None, max_length=500)

    @field_validator("descricao", "imagem")
    @classmethod
    def campo_opcional(cls, valor):
        return valor or None

    @field_validator("imagem")
    @classmethod
    def validar_imagem(cls, imagem):
        if imagem and not imagem.startswith(("http://", "https://")):
            raise ValueError("A imagem deve ser um link http ou https.")
        return imagem

    @field_validator("preco", mode="before")
    @classmethod
    def arredondar_preco(cls, preco):
        try:
            return Decimal(str(preco)).quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError):
            raise ValueError("Informe um preço válido.") from None


def validar(modelo, dados):
    try:
        return modelo.model_validate(dados).model_dump()
    except ValidationError as erro:
        mensagens = {
            "nome": "O nome deve ter de 2 a 150 caracteres.",
            "email": "Informe um e-mail válido.",
            "senha": "A senha deve ter pelo menos 8 caracteres e no máximo 72 bytes.",
            "descricao": "A descrição pode ter no máximo 1000 caracteres.",
            "categoria": "A categoria pode ter no máximo 100 caracteres.",
            "imagem": "A imagem deve ser um link http(s) de até 500 caracteres.",
            "preco": "O preço deve ser um número maior que zero.",
        }
        campos = {str(item["loc"][0]): mensagens.get(item["loc"][0], "Valor inválido.") for item in erro.errors()}
        raise ErroValidacao("Dados inválidos.", campos) from None


def validar_restaurante(dados):
    return validar(DadosRestaurante, dados)


def validar_alimento(dados):
    return validar(DadosAlimento, dados)
