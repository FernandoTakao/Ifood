/* =====================================================================
   api.js — configuração e funções de requisição HTTP (fetch)
   Todas as URLs da API ficam NESTE arquivo.
   ===================================================================== */

// Vazio = mesmo endereço do site (o Flask serve a página e a API juntos).
// Só preencha se a API estiver em outro endereço, ex.: "http://localhost:5000"
const API_URL = "";

const ENDPOINTS = {
  restaurantes: `${API_URL}/restaurantes`,
  restaurante: (idRestaurante) => `${API_URL}/restaurantes/${idRestaurante}`,
  produtosDoRestaurante: (idRestaurante) => `${API_URL}/restaurantes/${idRestaurante}/alimentos`,
  alimentos: `${API_URL}/alimentos`,
  usuarioAtual: `${API_URL}/restaurantes/atual`,
  login: `${API_URL}/login`,
};

function comPaginacao(url, pagina, itensPorPagina, extras = {}) {
  const parametros = new URLSearchParams({ page: pagina, per_page: itensPorPagina, ...extras });
  return `${url}?${parametros}`;
}

// ---------------------------------------------------------------------
// Erro padronizado para a interface
// tipo: "rede" | "http" | "json"
// ---------------------------------------------------------------------
class ApiError extends Error {
  constructor(tipo, mensagem, status = null) {
    super(mensagem);
    this.tipo = tipo;
    this.status = status;
  }
}

// Função base: chama a URL e trata erros
async function requisicao(url, metodo = "GET", corpo = null) {
  const opcoes = { method: metodo, headers: { Accept: "application/json" }, credentials: "same-origin" };
  const token = sessionStorage.getItem("token");
  if (token) opcoes.headers.Authorization = `Bearer ${token}`;
  if (corpo) {
    opcoes.headers["Content-Type"] = "application/json";
    opcoes.body = JSON.stringify(corpo);
  }

  let resposta;
  try {
    resposta = await fetch(url, opcoes);
  } catch (e) {
    throw new ApiError("rede", "Não foi possível conectar à API. Verifique se o servidor Flask está executando.");
  }

  if (resposta.status === 204) return null;

  let dados = null;
  try {
    dados = await resposta.json();
  } catch (e) {
    if (resposta.ok) throw new ApiError("json", "A API respondeu, mas o conteúdo não é um JSON válido.", resposta.status);
  }

  if (!resposta.ok) {
    // a API manda {"erro": "...", "campos": {campo: "mensagem"}}
    let mensagem = (dados && dados.erro) || `A API retornou erro HTTP ${resposta.status}.`;
    if (dados && dados.campos) mensagem += " " + Object.values(dados.campos).join(" ");
    throw new ApiError("http", mensagem, resposta.status);
  }
  return dados;
}

// ---------------------------------------------------------------------
// Consultas
// ---------------------------------------------------------------------
function listarRestaurantes(pagina, itensPorPagina) {
  return requisicao(comPaginacao(ENDPOINTS.restaurantes, pagina, itensPorPagina));
}

function buscarRestaurantes(termo, pagina, itensPorPagina) {
  return requisicao(comPaginacao(ENDPOINTS.restaurantes, pagina, itensPorPagina, { nome: termo }));
}

function obterRestaurante(idRestaurante) {
  return requisicao(ENDPOINTS.restaurante(idRestaurante));
}

function listarProdutosDoRestaurante(idRestaurante, pagina, itensPorPagina) {
  return requisicao(comPaginacao(ENDPOINTS.produtosDoRestaurante(idRestaurante), pagina, itensPorPagina));
}

function buscarProdutos(termo, pagina, itensPorPagina) {
  return requisicao(comPaginacao(ENDPOINTS.alimentos, pagina, itensPorPagina, { nome: termo }));
}

// ---------------------------------------------------------------------
// Usuário e login
// ---------------------------------------------------------------------
async function entrar(dados) {
  const resposta = await requisicao(ENDPOINTS.login, "POST", dados);
  sessionStorage.setItem("token", resposta.token);
}

function sair() {
  sessionStorage.removeItem("token");
}

function obterUsuarioAtual() {
  return requisicao(ENDPOINTS.usuarioAtual);
}

// ---------------------------------------------------------------------
// Inserções (exigem login)
// ---------------------------------------------------------------------
function criarRestaurante(dados) {
  return requisicao(ENDPOINTS.restaurantes, "POST", dados);
}

function criarProduto(idRestaurante, dados) {
  return requisicao(ENDPOINTS.produtosDoRestaurante(idRestaurante), "POST", dados);
}
