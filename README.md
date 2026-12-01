# IFOOD API

<<<<<<< HEAD
API JSON em Flask para consultar e cadastrar restaurantes e alimentos, com login do restaurante. Usa MySQL como banco de dados.
=======
API JSON em Flask para consultar e cadastrar restaurantes e alimentos, com login de usuários. Usa MySQL como banco de dados.
>>>>>>> origin/main

## Pré-requisitos

- Docker e Docker Compose

## Como executar

1. Construa e inicie a aplicação e o MySQL:

   ```bash
   docker compose up --build -d
   ```

<<<<<<< HEAD
   Na primeira vez, o Docker cria as tabelas `restaurantes` e `alimentos` e os dados de exemplo de `database/init.sql`.
   Se o banco já existia antes desta mudança, execute uma vez a migração, sem apagar os dados:

   ```bash
   docker compose exec -T mysql mysql -uifood_user -pifood_password ifood < database/migracao_restaurantes.sql
   ```

   Os restaurantes antigos continuam disponíveis para consulta, mas não possuem credenciais de login. Cadastre um novo restaurante para testar o login. A tabela antiga `usuarios` é preservada, mas não é mais usada.

2. Acesse `http://localhost:5000`. Para acompanhar as mensagens da aplicação:

   ```bash
   docker compose logs -f app
   ```

O Compose conecta a aplicação ao banco pelo nome `mysql`. Para manter a mesma chave JWT após reiniciar, defina `SECRET_KEY` no ambiente antes de iniciar o Compose:

```bash
export SECRET_KEY="uma-frase-longa-e-dificil"
docker compose up --build -d
```

Sem essa variável, uma chave aleatória é criada a cada execução e os tokens deixam de funcionar quando a aplicação reinicia.

### Execução local sem container para o Flask

Com Python 3 instalado, inicie somente o banco com `docker compose up -d mysql`. Depois:

1. Crie e ative um ambiente virtual:
=======
   Na primeira vez, o Docker cria o banco, as tabelas (`usuarios`, `restaurantes`, `alimentos`) e os dados de exemplo de `database/init.sql`.
   Se você já tinha o banco criado antes de existir a tabela `usuarios`, apague o volume e suba de novo: `docker compose down -v` e depois `docker compose up -d`.

2. Crie e ative um ambiente virtual:
>>>>>>> origin/main

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   No Windows: `.venv\Scripts\activate`

<<<<<<< HEAD
2. Instale as dependências:
=======
3. Instale as dependências:
>>>>>>> origin/main

   ```bash
   pip install -r requirements.txt
   ```

<<<<<<< HEAD
3. (Opcional) Defina uma chave secreta para assinar os tokens JWT:
=======
4. (Opcional) Defina uma chave secreta para a sessão de login. Sem ela, uma chave aleatória é criada a cada execução e os logins caem quando o servidor reinicia:
>>>>>>> origin/main

   ```bash
   export SECRET_KEY="uma-frase-longa-e-dificil"      # Windows: set SECRET_KEY=...
   ```

   Os dados de conexão com o banco também podem vir de variáveis de ambiente (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`). Se não existirem, valem os valores do `docker-compose.yml`.

<<<<<<< HEAD
4. Execute e acesse `http://localhost:5000`:
=======
5. Execute e acesse `http://localhost:5000`:
>>>>>>> origin/main

   ```bash
   python app.py
   ```

<<<<<<< HEAD
   Abra a página nesse endereço para acessar a interface e a API juntas.
=======
   Abra a página sempre por esse endereço (e não por outro servidor), porque o login usa um cookie que só funciona quando a página e a API estão no mesmo endereço.
>>>>>>> origin/main

## Estrutura (MVC)

```
app.py                  rotas e tratamento de erros
<<<<<<< HEAD
Dockerfile              imagem da aplicação Flask
docker-compose.yml      aplicação e MySQL
config.py               chave secreta e dados do banco
database.py             conexão com o MySQL
controllers/            recebem a requisição, validam e respondem
  auth.py               verificação do token JWT
  authController.py     login
=======
config.py               chave secreta e dados do banco
database.py             conexão com o MySQL
controllers/            recebem a requisição, validam e respondem
  auth.py               decorator login_required
  authController.py     cadastro, login, logout
>>>>>>> origin/main
  validacao.py          regras de validação dos campos
  restaurantController.py, alimentoController.py, pagination.py
models/                 consultas SQL (sempre com parâmetros)
database/init.sql       criação das tabelas
static/                 front-end (HTML, CSS e JavaScript)
```

## Rotas

| Método | Rota | Login | O que faz |
|---|---|---|---|
<<<<<<< HEAD
| POST | `/login` | não | autentica o restaurante |
| GET | `/restaurantes/atual` | sim | dados do restaurante identificado pelo token |
| GET | `/restaurantes?nome=` | não | lista restaurantes (o `nome` é opcional) |
| GET | `/restaurantes/<id>` | não | busca um restaurante |
| **POST** | **`/restaurantes`** | **não** | **cadastra restaurante com e-mail e senha** |
| GET | `/restaurantes/<id>/alimentos` | não | lista os alimentos do restaurante |
| **POST** | **`/restaurantes/<id>/alimentos`** | **sim** | **cadastra alimento no próprio restaurante** |
=======
| POST | `/usuarios` | não | cadastra usuário |
| POST | `/login` | não | entra |
| POST | `/logout` | não | sai |
| GET | `/usuarios/atual` | não | diz se há alguém logado |
| GET | `/restaurantes?nome=` | não | lista restaurantes (o `nome` é opcional) |
| GET | `/restaurantes/<id>` | não | busca um restaurante |
| **POST** | **`/restaurantes`** | **sim** | **cadastra restaurante** |
| GET | `/restaurantes/<id>/alimentos` | não | lista os alimentos do restaurante |
| **POST** | **`/restaurantes/<id>/alimentos`** | **sim** | **cadastra alimento** |
>>>>>>> origin/main
| GET | `/alimentos?nome=` | não | busca alimentos pelo nome |

As listas aceitam `page` (padrão 1) e `per_page` (padrão 6, máximo 100) e respondem com `total`, `page`, `per_page` e `total_pages`.

<<<<<<< HEAD
Códigos usados: `200` ok, `201` criado, `400` dados inválidos, `401` sem login ou senha errada, `403` restaurante diferente, `404` não encontrado, `409` e-mail já cadastrado, `429` limite de requisições, `503` banco indisponível. Todo erro vem como `{"erro": "mensagem"}`; erros de campo trazem também `"campos"`.
=======
Códigos usados: `200` ok, `201` criado, `204` sem conteúdo, `400` dados inválidos, `401` sem login ou senha errada, `404` não encontrado, `409` e-mail já cadastrado, `503` banco indisponível. Todo erro vem como `{"erro": "mensagem"}`; erros de campo trazem também `"campos"`.
>>>>>>> origin/main

Exemplo de erro de validação:

```json
<<<<<<< HEAD
{"erro": "Dados inválidos.", "campos": {"senha": "A senha deve ter pelo menos 8 caracteres e no máximo 72 bytes."}}
=======
{"erro": "Dados inválidos.", "campos": {"senha": "A senha deve ter de 8 a 128 caracteres."}}
>>>>>>> origin/main
```

## Segurança

<<<<<<< HEAD
- Senhas guardadas só como hash (`bcrypt`), nunca em texto puro. O bcrypt aceita senhas de até 72 bytes em UTF-8.
- Todas as consultas SQL usam parâmetros (`%s`), o que evita SQL injection.
- O cadastro de alimentos verifica o JWT (resposta `401`) e o ID do restaurante no token deve corresponder ao da rota (`403` em caso de divergência). O cadastro de restaurante é público para permitir a criação da conta.
- O login retorna um JWT assinado, válido por uma hora. Envie-o nas rotas protegidas com `Authorization: Bearer <token>`.
- O token contém o ID do restaurante e o horário de expiração; o nome é consultado no banco.
- A interface guarda o token em `sessionStorage` e o apaga ao sair. Sair não invalida cópias do token, que continuam válidas até expirar.
- O Flask-Limiter limita cada endereço IP a 100 requisições por minuto, com limites de 5 tentativas de login e 10 cadastros por minuto. Os contadores ficam na memória e são reiniciados junto com o servidor; essa configuração é para uma única instância.
=======
- Senhas guardadas só como hash (`werkzeug.security`), nunca em texto puro.
- Todas as consultas SQL usam parâmetros (`%s`), o que evita SQL injection.
- Só usuários logados inserem dados (`@login_required`, resposta `401`).
- Cookie de sessão com `HttpOnly` (o JavaScript não lê) e `SameSite=Lax`.
>>>>>>> origin/main
- As rotas de escrita só aceitam JSON, e o tamanho da requisição é limitado a 1 MB.
- Login responde a mesma mensagem para e-mail ou senha errados.
- Credenciais do banco e chave secreta ficam em variáveis de ambiente.
- O front insere texto com `textContent`, então o conteúdo vindo da API nunca vira HTML.
<<<<<<< HEAD
- Use HTTPS ao publicar a aplicação para proteger a senha e o token durante o trânsito.

O enunciado exige aprovação prévia do professor para as bibliotecas utilizadas; confirme a aprovação das dependências, inclusive PyJWT e Flask-Limiter.
=======
>>>>>>> origin/main

## Encerrar o banco

```bash
docker compose down
```

Para apagar também os dados: `docker compose down -v`.
