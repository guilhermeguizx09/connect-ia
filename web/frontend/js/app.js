
const API_URL = "http://127.0.0.1:8000";

let token = localStorage.getItem("connect_token");
let conversaAtual = null;
let modoCadastro = false;
let enviando = false;
let secaoAtual = "chat";
let tipoEdicao = null;
let registroEdicao = null;

const $ = (id) => document.getElementById(id);

// ==========================================
// AUTENTICAÇÃO
// ==========================================

const authOverlay = $("authOverlay");
const authForm = $("authForm");
const authError = $("authError");
const authTitle = $("authTitle");
const authDescription = $("authDescription");
const authSwitch = $("authSwitch");
const authSwitchText = $("authSwitchText");
const authSubmit = $("authSubmit");

function configurarCampoNome() {
    let campo = $("authName");

    if (modoCadastro && !campo) {
        const label = document.createElement("label");
        label.htmlFor = "authName";
        label.id = "authNameLabel";
        label.textContent = "Nome";

        campo = document.createElement("input");
        campo.type = "text";
        campo.id = "authName";
        campo.placeholder = "Seu nome";
        campo.minLength = 2;
        campo.maxLength = 100;
        campo.required = true;

        const labelEmail = authForm.querySelector('label[for="authEmail"]');

        authForm.insertBefore(label, labelEmail);
        authForm.insertBefore(campo, labelEmail);
    }

    if (!modoCadastro) {
        const label = $("authNameLabel");
        campo = $("authName");

        if (label) label.remove();
        if (campo) campo.remove();
    }
}

function mostrarLogin() {
    authOverlay.classList.add("active");
    authError.textContent = "";
}

function esconderLogin() {
    authOverlay.classList.remove("active");
}

function limparToken() {
    token = null;
    localStorage.removeItem("connect_token");
    conversaAtual = null;
    $("messages").innerHTML = "";
    mostrarLogin();
}

function atualizarModoAutenticacao() {
    configurarCampoNome();

    authTitle.textContent = modoCadastro
        ? "Criar sua conta"
        : "Bem-vindo!";

    authDescription.textContent = modoCadastro
        ? "Cadastre-se para começar a usar o Connect-IA."
        : "Entre na sua conta para continuar.";

    authSubmit.textContent = modoCadastro ? "Criar conta" : "Entrar";

    authSwitchText.textContent = modoCadastro
        ? "Já tem uma conta?"
        : "Ainda não tem conta?";

    authSwitch.textContent = modoCadastro ? "Entrar" : "Criar conta";

    authError.textContent = "";
    authError.style.color = "#ff7777";
}

authSwitch.addEventListener("click", () => {
    modoCadastro = !modoCadastro;
    atualizarModoAutenticacao();
});

// ==========================================
// COMUNICAÇÃO COM O BACKEND
// ==========================================

async function requisicao(endpoint, opcoes = {}) {
    const cabecalhos = {
        ...(opcoes.headers || {})
    };

    if (opcoes.body && !cabecalhos["Content-Type"]) {
        cabecalhos["Content-Type"] = "application/json";
    }

    if (token) {
        cabecalhos.Authorization = `Bearer ${token}`;
    }

    const resposta = await fetch(`${API_URL}${endpoint}`, {
        ...opcoes,
        headers: cabecalhos
    });

    const dados = await resposta.json().catch(() => ({}));

    if (resposta.status === 401 && endpoint !== "/auth/login") {
        limparToken();
        throw new Error("Sua sessão expirou. Entre novamente.");
    }

    if (!resposta.ok) {
        let mensagem = dados.detail || `Erro na solicitação (${resposta.status}).`;

        if (Array.isArray(mensagem)) {
            mensagem = mensagem.map(item => item.msg || "Dados inválidos").join(", ");
        }

        throw new Error(mensagem);
    }

    return dados;
}

// ==========================================
// LOGIN E CADASTRO
// ==========================================

authForm.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const email = $("authEmail").value.trim();
    const senha = $("authPassword").value;

    authSubmit.disabled = true;
    authError.textContent = "";

    try {
        if (modoCadastro) {
            const nome = $("authName").value.trim();

            await requisicao("/auth/registrar", {
                method: "POST",
                body: JSON.stringify({ nome, email, senha })
            });

            modoCadastro = false;
            atualizarModoAutenticacao();

            authError.style.color = "#00e676";
            authError.textContent =
                "Cadastro realizado! Agora entre com seus dados.";

            return;
        }

        const dados = await requisicao("/auth/login", {
            method: "POST",
            body: JSON.stringify({ email, senha })
        });

        token = dados.access_token;

        if (!token) {
            throw new Error("O servidor não retornou o token de acesso.");
        }

        localStorage.setItem("connect_token", token);

        await carregarUsuario();
        esconderLogin();
        await carregarConversas();

    } catch (erro) {
        authError.style.color = "#ff7777";
        authError.textContent = erro.message;

    } finally {
        authSubmit.disabled = false;
        authSubmit.textContent = modoCadastro ? "Criar conta" : "Entrar";
    }
});

// ==========================================
// PERFIL DO USUÁRIO
// ==========================================

async function carregarUsuario() {
    const usuario = await requisicao("/auth/me");

    const nome = usuario.nome || usuario.email || "Usuário";

    $("userName").textContent = nome;
    $("userAvatar").textContent = nome.charAt(0).toUpperCase();
}

// ==========================================
// CHAT
// ==========================================

function adicionarMensagem(papel, texto) {
    const area = $("messages");
    const mensagem = document.createElement("div");

    mensagem.className = `message ${papel}`;

    const balao = document.createElement("div");
    balao.className = "message-bubble";

    const rotulo = document.createElement("span");
    rotulo.className = "message-label";
    rotulo.textContent = papel === "user" ? "VOCÊ" : "CONNECT-IA";

    const conteudo = document.createElement("div");
    conteudo.textContent = texto;

    balao.appendChild(rotulo);
    balao.appendChild(conteudo);
    mensagem.appendChild(balao);
    area.appendChild(mensagem);

    area.scrollTop = area.scrollHeight;
}

function mostrarCarregamento() {
    const area = $("messages");
    const elemento = document.createElement("div");

    elemento.id = "loadingMessage";
    elemento.className = "message assistant";

    const balao = document.createElement("div");
    balao.className = "message-bubble";
    balao.textContent = "Connect-IA está pensando...";

    elemento.appendChild(balao);
    area.appendChild(elemento);

    area.scrollTop = area.scrollHeight;
}

function removerCarregamento() {
    const elemento = $("loadingMessage");
    if (elemento) elemento.remove();
}

// ==========================================
// HISTÓRICO DE CONVERSAS
// ==========================================

async function carregarConversas() {
    const conversas = await requisicao("/conversas");

    const lista = $("historyList");
    lista.innerHTML = "";

    if (!Array.isArray(conversas) || conversas.length === 0) {
        const vazio = document.createElement("p");
        vazio.className = "empty-history";
        vazio.textContent = "Suas conversas aparecerão aqui.";
        lista.appendChild(vazio);
        return;
    }

    conversas.forEach((conversa) => {
        const botao = document.createElement("button");

        botao.className = "suggestion";
        botao.style.width = "100%";
        botao.style.marginBottom = "8px";
        botao.style.padding = "12px";
        botao.textContent = conversa.titulo || "Nova conversa";

        botao.addEventListener("click", () => {
            abrirConversa(conversa.id);
        });

        lista.appendChild(botao);
    });
}

async function criarConversa() {
    const dados = await requisicao("/conversas", {
        method: "POST",
        body: JSON.stringify({ titulo: "Nova conversa" })
    });

    conversaAtual = dados.id;

    $("messages").innerHTML = "";
    $("welcome").style.display = "none";

    await carregarConversas();

    return conversaAtual;
}

async function abrirConversa(id) {
    try {
        const dados = await requisicao(`/conversas/${id}`);

        conversaAtual = dados.id;

        const mensagens = dados.mensagens || [];

        $("messages").innerHTML = "";
        $("welcome").style.display = mensagens.length > 0 ? "none" : "block";

        mensagens.forEach((mensagem) => {
            adicionarMensagem(mensagem.papel, mensagem.conteudo);
        });

        mostrarSecao("chat");
        $("sidebar").classList.remove("open");

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================
// ENVIAR PERGUNTA PARA A IA
// ==========================================

async function enviarPergunta(pergunta) {
    if (enviando || !pergunta.trim()) return;

    enviando = true;
    $("sendButton").disabled = true;
    $("welcome").style.display = "none";

    try {
        if (!conversaAtual) {
            await criarConversa();
        }

        adicionarMensagem("user", pergunta);
        $("messageInput").value = "";

        mostrarCarregamento();

        const dados = await requisicao(
            `/conversas/${conversaAtual}/perguntar`,
            {
                method: "POST",
                body: JSON.stringify({ conteudo: pergunta })
            }
        );

        removerCarregamento();

        if (!dados.resposta) {
            throw new Error("A IA não retornou uma resposta válida.");
        }

        adicionarMensagem("assistant", dados.resposta);
        await carregarConversas();

    } catch (erro) {
        removerCarregamento();

        adicionarMensagem(
            "assistant",
            `Não foi possível responder: ${erro.message}`
        );

    } finally {
        enviando = false;
        $("sendButton").disabled = false;
        $("messageInput").focus();
    }
}

$("chatForm").addEventListener("submit", (evento) => {
    evento.preventDefault();
    enviarPergunta($("messageInput").value);
});

$("newChat").addEventListener("click", () => {
    conversaAtual = null;

    $("messages").innerHTML = "";
    $("welcome").style.display = "block";

    mostrarSecao("chat");
    $("sidebar").classList.remove("open");
});

// ==========================================
// GERENCIAMENTO DE ATLETAS, TREINOS E JOGOS
// ==========================================

const modulos = {
    atletas: {
        titulo: "Atletas",
        descricao: "Cadastre e organize os atletas.",
        endpoint: "/atletas",
        campos: [
            { nome: "nome", titulo: "Nome do atleta", tipo: "text", obrigatorio: true },
            { nome: "idade", titulo: "Idade", tipo: "number", obrigatorio: true },
            { nome: "modalidade", titulo: "Modalidade", tipo: "text", obrigatorio: true }
        ],
        colunas: [
            { nome: "nome", titulo: "Nome" },
            { nome: "idade", titulo: "Idade" },
            { nome: "modalidade", titulo: "Modalidade" }
        ]
    },

    treinos: {
        titulo: "Treinos",
        descricao: "Organize os treinamentos.",
        endpoint: "/treinos",
        campos: [
            { nome: "nome", titulo: "Nome do treino", tipo: "text", obrigatorio: true },
            { nome: "modalidade", titulo: "Modalidade", tipo: "text", obrigatorio: true },
            { nome: "data", titulo: "Data", tipo: "date", obrigatorio: true },
            { nome: "observacao", titulo: "Observações", tipo: "textarea", obrigatorio: false }
        ],
        colunas: [
            { nome: "nome", titulo: "Treino" },
            { nome: "modalidade", titulo: "Modalidade" },
            { nome: "data", titulo: "Data" },
            { nome: "observacao", titulo: "Observações" }
        ]
    },

    jogos: {
        titulo: "Jogos",
        descricao: "Registre partidas e competições.",
        endpoint: "/jogos",
        campos: [
            { nome: "adversario", titulo: "Adversário", tipo: "text", obrigatorio: true },
            { nome: "modalidade", titulo: "Modalidade", tipo: "text", obrigatorio: true },
            { nome: "data", titulo: "Data", tipo: "date", obrigatorio: true },
            { nome: "local", titulo: "Local", tipo: "text", obrigatorio: false },
            { nome: "resultado", titulo: "Resultado", tipo: "text", obrigatorio: false },
            { nome: "observacao", titulo: "Observações", tipo: "textarea", obrigatorio: false }
        ],
        colunas: [
            { nome: "adversario", titulo: "Adversário" },
            { nome: "modalidade", titulo: "Modalidade" },
            { nome: "data", titulo: "Data" },
            { nome: "local", titulo: "Local" },
            { nome: "resultado", titulo: "Resultado" }
        ]
    }
};

let areaGestao = null;

function adicionarEstilosGestao() {
    if ($("gestaoStyles")) return;

    const estilo = document.createElement("style");
    estilo.id = "gestaoStyles";

    estilo.textContent = `
        .gestao-nav {
            display: grid;
            gap: 7px;
            margin: 18px 0;
        }

        .gestao-nav button {
            width: 100%;
            padding: 12px;
            text-align: left;
            color: #ddd;
            background: #151a17;
            border: 1px solid #29332d;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
        }

        .gestao-nav button:hover,
        .gestao-nav button.ativo {
            color: #00e676;
            border-color: #00a651;
            background: #10251a;
        }

        .gestao-area {
            display: none;
            width: 100%;
            padding: 24px;
            overflow-y: auto;
        }

        .gestao-area.ativa {
            display: block;
        }

        .gestao-cabecalho {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 22px;
        }

        .gestao-cabecalho h1 {
            color: #fff;
            margin: 0 0 6px;
        }

        .gestao-cabecalho p {
            color: #aaa;
            margin: 0;
        }

        .gestao-botao {
            background: #00a651;
            color: #fff;
            border: none;
            padding: 11px 17px;
            border-radius: 7px;
            cursor: pointer;
            font-weight: bold;
        }

        .gestao-botao:hover {
            background: #00c263;
        }

        .gestao-botao.secundario {
            background: #303a33;
        }

        .gestao-form {
            background: #111713;
            border: 1px solid #26342b;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 22px;
            max-width: 650px;
        }

        .gestao-form h2 {
            color: #00e676;
            margin-top: 0;
        }

        .gestao-campo {
            display: grid;
            gap: 7px;
            margin-bottom: 14px;
        }

        .gestao-campo label {
            color: #ddd;
            font-size: 14px;
        }

        .gestao-campo input,
        .gestao-campo textarea {
            width: 100%;
            padding: 11px;
            background: #080b09;
            color: #fff;
            border: 1px solid #354139;
            border-radius: 6px;
            font: inherit;
        }

        .gestao-campo textarea {
            min-height: 90px;
            resize: vertical;
        }

        .gestao-acoes {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }

        .gestao-lista {
            display: grid;
            gap: 12px;
        }

        .gestao-item {
            background: #111713;
            border: 1px solid #26342b;
            border-radius: 9px;
            padding: 16px;
        }

        .gestao-item h3 {
            color: #00e676;
            margin: 0 0 10px;
        }

        .gestao-item p {
            color: #ccc;
            margin: 6px 0;
            overflow-wrap: anywhere;
        }

        .gestao-item .gestao-acoes {
            margin-top: 14px;
        }

        .gestao-mensagem {
            color: #bbb;
            padding: 15px 0;
        }

        .gestao-erro {
            color: #ff7777;
            margin: 12px 0;
        }

        @media (max-width: 600px) {
            .gestao-area {
                padding: 16px;
            }

            .gestao-cabecalho {
                align-items: flex-start;
            }
        }
    `;

    document.head.appendChild(estilo);
}

function criarNavegacaoGestao() {
    if ($("gestaoNav")) return;

    const nav = document.createElement("div");
    nav.id = "gestaoNav";
    nav.className = "gestao-nav";

    const itens = [
        { id: "chat", texto: "💬 Chat Connect-IA" },
        { id: "atletas", texto: "🏃 Atletas" },
        { id: "treinos", texto: "📋 Treinos" },
        { id: "jogos", texto: "🏆 Jogos" }
    ];

    itens.forEach(item => {
        const botao = document.createElement("button");
        botao.textContent = item.texto;
        botao.dataset.secao = item.id;

        botao.addEventListener("click", () => {
            if (item.id === "chat") {
                mostrarSecao("chat");
            } else {
                abrirGestao(item.id);
            }

            $("sidebar").classList.remove("open");
        });

        nav.appendChild(botao);
    });

    const titulo = $("historyList");
    titulo.parentElement.insertBefore(nav, titulo);
}


function criarAreaGestao() {
    if (areaGestao) return;

    areaGestao = document.createElement("section");
    areaGestao.id = "gestaoArea";
    areaGestao.className = "gestao-area";

    const chatArea = $("chatArea");
    const composer = document.querySelector(".composer-area");

    chatArea.appendChild(areaGestao);

    if (composer) {
        composer.style.display = "block";
    }
}


function atualizarNavegacao() {
    document.querySelectorAll("#gestaoNav button").forEach(botao => {
        botao.classList.toggle(
            "ativo",
            botao.dataset.secao === secaoAtual
        );
    });
}


function mostrarSecao(secao) {
    secaoAtual = secao;

    const chatAtivo = secao === "chat";

    $("welcome").style.display = chatAtivo && !conversaAtual ? "block" : "none";
    $("messages").style.display = chatAtivo ? "block" : "none";

    const composer = document.querySelector(".composer-area");

    if (composer) {
        composer.style.display = chatAtivo ? "block" : "none";
    }

    if (areaGestao) {
        areaGestao.style.display = chatAtivo ? "none" : "block";
        areaGestao.classList.toggle("ativa", !chatAtivo);
    }

    atualizarNavegacao();
}


function criarCampoFormulario(campo, valor = "") {
    const grupo = document.createElement("div");
    grupo.className = "gestao-campo";

    const label = document.createElement("label");
    label.textContent = campo.titulo;
    label.htmlFor = `campo-${campo.nome}`;

    let entrada;

    if (campo.tipo === "textarea") {
        entrada = document.createElement("textarea");
    } else {
        entrada = document.createElement("input");
        entrada.type = campo.tipo;
    }

    entrada.id = `campo-${campo.nome}`;
    entrada.name = campo.nome;
    entrada.required = campo.obrigatorio;

    if (campo.tipo === "number") {
        entrada.min = "1";
        entrada.max = "120";
    }

    entrada.value = valor ?? "";

    grupo.appendChild(label);
    grupo.appendChild(entrada);

    return grupo;
}

function mostrarFormulario(tipo, configuracao) {
    const formularioAntigo = $("gestaoForm");
    if (formularioAntigo) formularioAntigo.remove();

    const formulario = document.createElement("form");
    formulario.id = "gestaoForm";
    formulario.className = "gestao-form";

    const titulo = document.createElement("h2");
    titulo.textContent = registroEdicao ? "Editar registro" : `Novo registro`;
    formulario.appendChild(titulo);

    configuracao.campos.forEach(campo => {
        const valor = registroEdicao ? registroEdicao[campo.nome] : "";
        formulario.appendChild(criarCampoFormulario(campo, valor));
    });

    const acoes = document.createElement("div");
    acoes.className = "gestao-acoes";

    const salvar = document.createElement("button");
    salvar.type = "submit";
    salvar.className = "gestao-botao";
    salvar.textContent = registroEdicao ? "Salvar alterações" : "Cadastrar";

    const cancelar = document.createElement("button");
    cancelar.type = "button";
    cancelar.className = "gestao-botao secundario";
    cancelar.textContent = "Cancelar";

    cancelar.addEventListener("click", () => {
        tipoEdicao = null;
        registroEdicao = null;
        formulario.remove();
    });

    acoes.appendChild(salvar);
    acoes.appendChild(cancelar);
    formulario.appendChild(acoes);

    formulario.addEventListener("submit", async (evento) => {
        evento.preventDefault();

        salvar.disabled = true;

        const dados = {};

        configuracao.campos.forEach(campo => {
            const entrada = formulario.elements[campo.nome];
            let valor = entrada.value.trim();

            if (campo.tipo === "number") {
                valor = Number(valor);
            }

            dados[campo.nome] = valor === "" ? null : valor;
        });

        try {
            let endpoint = configuracao.endpoint;
            let metodo = "POST";

            if (registroEdicao) {
                endpoint += `/${registroEdicao.id}`;
                metodo = "PUT";
            }

            await requisicao(endpoint, {
                method: metodo,
                body: JSON.stringify(dados)
            });

            tipoEdicao = null;
            registroEdicao = null;

            await carregarRegistros(tipo);

        } catch (erro) {
            alert(erro.message);
            salvar.disabled = false;
        }
    });

    areaGestao.insertBefore(formulario, $("gestaoLista"));
}

async function carregarRegistros(tipo) {
    const configuracao = modulos[tipo];
    const lista = $("gestaoLista");

    lista.innerHTML = "";

    const carregando = document.createElement("p");
    carregando.className = "gestao-mensagem";
    carregando.textContent = "Carregando registros...";
    lista.appendChild(carregando);

    try {
        const registros = await requisicao(configuracao.endpoint);

        lista.innerHTML = "";

        if (!Array.isArray(registros) || registros.length === 0) {
            const vazio = document.createElement("p");
            vazio.className = "gestao-mensagem";
            vazio.textContent = "Nenhum registro cadastrado ainda.";
            lista.appendChild(vazio);
            return;
        }

        registros.forEach(registro => {
            const item = document.createElement("article");
            item.className = "gestao-item";

            const titulo = document.createElement("h3");

            const campoTitulo = tipo === "jogos"
                ? "adversario"
                : "nome";

            titulo.textContent = registro[campoTitulo] || "Registro";
            item.appendChild(titulo);

            configuracao.colunas.forEach(coluna => {
                const paragrafo = document.createElement("p");
                const valor = registro[coluna.nome];

                paragrafo.textContent =
                    `${coluna.titulo}: ${valor || "Não informado"}`;

                item.appendChild(paragrafo);
            });

            const acoes = document.createElement("div");
            acoes.className = "gestao-acoes";

            const editar = document.createElement("button");
            editar.className = "gestao-botao secundario";
            editar.textContent = "Editar";

            editar.addEventListener("click", () => {
                registroEdicao = registro;
                tipoEdicao = tipo;
                mostrarFormulario(tipo, configuracao);
                $("gestaoForm").scrollIntoView({ behavior: "smooth" });
            });

            const excluir = document.createElement("button");
            excluir.className = "gestao-botao secundario";
            excluir.textContent = "Excluir";

            excluir.addEventListener("click", async () => {
                const confirmar = confirm(
                    "Tem certeza de que deseja excluir este registro?"
                );

                if (!confirmar) return;

                excluir.disabled = true;

                try {
                    await requisicao(
                        `${configuracao.endpoint}/${registro.id}`,
                        { method: "DELETE" }
                    );

                    await carregarRegistros(tipo);

                } catch (erro) {
                    alert(erro.message);
                    excluir.disabled = false;
                }
            });

            acoes.appendChild(editar);
            acoes.appendChild(excluir);
            item.appendChild(acoes);

            lista.appendChild(item);
        });

    } catch (erro) {
        lista.innerHTML = "";

        const mensagem = document.createElement("p");
        mensagem.className = "gestao-erro";
        mensagem.textContent = `Erro ao carregar: ${erro.message}`;

        lista.appendChild(mensagem);
    }
}

async function abrirGestao(tipo) {
    if (!modulos[tipo]) return;

    secaoAtual = tipo;
    tipoEdicao = null;
    registroEdicao = null;

    mostrarSecao(tipo);

    const configuracao = modulos[tipo];

    areaGestao.innerHTML = "";

    const cabecalho = document.createElement("div");
    cabecalho.className = "gestao-cabecalho";

    const textos = document.createElement("div");

    const titulo = document.createElement("h1");
    titulo.textContent = configuracao.titulo;

    const descricao = document.createElement("p");
    descricao.textContent = configuracao.descricao;

    textos.appendChild(titulo);
    textos.appendChild(descricao);

    const novo = document.createElement("button");
    novo.className = "gestao-botao";
    novo.textContent = "+ Novo cadastro";

    novo.addEventListener("click", () => {
        registroEdicao = null;
        tipoEdicao = null;
        mostrarFormulario(tipo, configuracao);
        $("gestaoForm").scrollIntoView({ behavior: "smooth" });
    });

    cabecalho.appendChild(textos);
    cabecalho.appendChild(novo);

    const lista = document.createElement("div");
    lista.id = "gestaoLista";
    lista.className = "gestao-lista";

    areaGestao.appendChild(cabecalho);
    areaGestao.appendChild(lista);

    await carregarRegistros(tipo);
}

// ==========================================
// SUGESTÕES DO CHAT
// ==========================================

document.querySelectorAll(".suggestion[data-question]").forEach(botao => {
    botao.addEventListener("click", () => {
        const pergunta = botao.dataset.question;

        if (pergunta) {
            mostrarSecao("chat");
            enviarPergunta(pergunta);
        }
    });
});

// ==========================================
// MENU E SAÍDA
// ==========================================

$("logoutButton").addEventListener("click", () => {
    limparToken();
});

$("menuButton").addEventListener("click", () => {
    $("sidebar").classList.toggle("open");
});

// ==========================================
// INICIALIZAÇÃO
// ==========================================

async function iniciarAplicacao() {
    adicionarEstilosGestao();
    criarNavegacaoGestao();
    criarAreaGestao();

    if (!token) {
        mostrarLogin();
        return;
    }

    try {
        await carregarUsuario();
        esconderLogin();
        await carregarConversas();
        mostrarSecao("chat");

    } catch (erro) {
        limparToken();
    }
}

iniciarAplicacao();
