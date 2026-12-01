/* =====================================================================
   usuario.js — login, cadastro e formulários de inserção
   Usa $, el, estadoRest, estadoProd e as funções de carregar de app.js
   ===================================================================== */

let usuario = null; // null = visitante

async function carregarUsuario() {
  try {
    const dados = await obterUsuarioAtual();
    usuario = dados.logado ? dados : null;
  } catch (erro) {
    usuario = null;
  }
  atualizarTela();
}

// Mostra ou esconde botões conforme o login
function atualizarTela() {
  const area = $("area-usuario");
  area.replaceChildren();

  if (usuario) {
    const cardapioBtn = el("button", "btn btn-secundario", "Meu cardápio");
    cardapioBtn.type = "button";
    cardapioBtn.addEventListener("click", () => abrirCardapio({ id: usuario.id }));
    const sairBtn = el("button", "btn btn-secundario", "Sair");
    sairBtn.type = "button";
    sairBtn.addEventListener("click", aoSair);
    area.append(el("span", "ola", `Olá, ${usuario.nome}`), cardapioBtn, sairBtn);
  } else {
    const entrarBtn = el("button", "btn btn-secundario", "Entrar");
    const criarBtn = el("button", "btn btn-secundario", "Cadastrar restaurante");
    entrarBtn.type = criarBtn.type = "button";
    entrarBtn.addEventListener("click", () => $("dialogo-login").showModal());
    criarBtn.addEventListener("click", () => $("dialogo-cadastro").showModal());
    area.append(entrarBtn, criarBtn);
  }

  $("btn-novo-produto").hidden = !(usuario && estadoProd.restaurante && String(usuario.id) === String(estadoProd.restaurante.id));
}

async function aoSair() {
  try {
    await sair();
  } finally {
    usuario = null;
    atualizarTela();
  }
}

// Liga um formulário: envia os dados, mostra o erro da API ou fecha o diálogo
function ligarFormulario(idForm, enviar, aoConcluir) {
  const form = $(idForm);
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = form.querySelector(".msg-erro");
    const botao = form.querySelector("button[type=submit]");
    msg.textContent = "";
    botao.disabled = true;
    try {
      await enviar(Object.fromEntries(new FormData(form)));
      form.reset();
      form.closest("dialog").close();
      await aoConcluir();
    } catch (erro) {
      msg.textContent = erro.message || "Ocorreu um erro inesperado.";
    } finally {
      botao.disabled = false;
    }
  });
}

ligarFormulario("form-login", entrar, carregarUsuario);

ligarFormulario(
  "form-cadastro",
  async (dados) => {
    await criarRestaurante(dados);
    await entrar({ email: dados.email, senha: dados.senha }); // já entra depois de cadastrar
  },
  carregarUsuario
);

ligarFormulario(
  "form-produto",
  (dados) => criarProduto(estadoProd.restaurante.id, dados),
  () => {
    estadoProd.pagina = 1;
    $("mensagem-produto").textContent = "Alimento cadastrado com sucesso.";
    return carregarProdutos();
  }
);

$("btn-novo-produto").addEventListener("click", () => {
  $("mensagem-produto").textContent = "";
  $("form-produto").querySelector(".msg-erro").textContent = "";
  $("dialogo-produto").showModal();
});

document.querySelectorAll("[data-fechar]").forEach((botao) => {
  botao.addEventListener("click", () => botao.closest("dialog").close());
});

carregarUsuario();
