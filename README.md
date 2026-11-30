# IFOOD API

API JSON em Flask para consultar e cadastrar restaurantes e alimentos, com login de usuários. Usa MySQL como banco de dados.

## Pré-requisitos

- Python 3
- Docker e Docker Compose

## Como executar

1. Inicie o banco de dados MySQL:

   ```bash
   docker compose up -d
   ```

   Na primeira vez, o Docker cria o banco, as tabelas (`usuarios`, `restaurantes`, `alimentos`) e os dados de exemplo de `database/init.sql`.
   Se você já tinha o banco criado antes de existir a tabela `usuarios`, apague o volume e suba de novo: `docker compose down -v` e depois `docker compose up -d`.

2. Crie e ative um ambiente virtual:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   No Windows: `.venv\Scripts\activate`

3. Instale as dependências:

   ```bash
   pip install Flask mysql-connector-python
   ```

4. (Opcional) Defina uma chave secreta para a sessão de login. Sem ela, uma chave aleatória é criada a cada execução e os logins caem quando o servidor reinicia:

   ```bash
   export SECRET_KEY="uma-frase-longa-e-dificil"      # Windows: set SECRET_KEY=...
   ```

   Os dados de conexão com o banco também podem vir de variáveis de ambiente (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`). Se não existirem, valem os valores do `docker-compose.yml`.

5. Execute e acesse `http://localhost:5000`:

   ```bash
   python app.py
   ```

   Abra a página sempre por esse endereço (e não por outro servidor), porque o login usa um cookie que só funciona quando a página e a API estão no mesmo endereço.

## Estrutura (MVC)

```
app.py                  rotas e tratamento de erros
config.py               chave secreta e dados do banco
database.py             conexão com o MySQL
controllers/            recebem a requisição, validam e respondem
  auth.py               decorator login_required
  authController.py     cadastro, login, logout
  validacao.py          regras de validação dos campos
  restaurantController.py, alimentoController.py, pagination.py
models/                 consultas SQL (sempre com parâmetros)
database/init.sql       criação das tabelas
static/                 front-end (HTML, CSS e JavaScript)
```

## Rotas

| Método | Rota | Login | O que faz |
|---|---|---|---|
| POST | `/usuarios` | não | cadastra usuário |
| POST | `/login` | não | entra |
| POST | `/logout` | não | sai |
| GET | `/usuarios/atual` | não | diz se há alguém logado |
| GET | `/restaurantes?nome=` | não | lista restaurantes (o `nome` é opcional) |
| GET | `/restaurantes/<id>` | não | busca um restaurante |
| **POST** | **`/restaurantes`** | **sim** | **cadastra restaurante** |
| GET | `/restaurantes/<id>/alimentos` | não | lista os alimentos do restaurante |
| **POST** | **`/restaurantes/<id>/alimentos`** | **sim** | **cadastra alimento** |
| GET | `/alimentos?nome=` | não | busca alimentos pelo nome |

As listas aceitam `page` (padrão 1) e `per_page` (padrão 6, máximo 100) e respondem com `total`, `page`, `per_page` e `total_pages`.

Códigos usados: `200` ok, `201` criado, `204` sem conteúdo, `400` dados inválidos, `401` sem login ou senha errada, `404` não encontrado, `409` e-mail já cadastrado, `503` banco indisponível. Todo erro vem como `{"erro": "mensagem"}`; erros de campo trazem também `"campos"`.

Exemplo de erro de validação:

```json
{"erro": "Dados inválidos.", "campos": {"senha": "A senha deve ter de 8 a 128 caracteres."}}
```

## Segurança

- Senhas guardadas só como hash (`werkzeug.security`), nunca em texto puro.
- Todas as consultas SQL usam parâmetros (`%s`), o que evita SQL injection.
- Só usuários logados inserem dados (`@login_required`, resposta `401`).
- Cookie de sessão com `HttpOnly` (o JavaScript não lê) e `SameSite=Lax`.
- As rotas de escrita só aceitam JSON, e o tamanho da requisição é limitado a 1 MB.
- Login responde a mesma mensagem para e-mail ou senha errados.
- Credenciais do banco e chave secreta ficam em variáveis de ambiente.
- O front insere texto com `textContent`, então o conteúdo vindo da API nunca vira HTML.

## Encerrar o banco

```bash
docker compose down
```

Para apagar também os dados: `docker compose down -v`.
