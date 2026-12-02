
async function api(caminho, opcoes = {}) {
  const resposta = await fetch(caminho, {
    ...opcoes,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...opcoes.headers,
    },
  });

  const dados = await resposta.json().catch(() => ({}));

  if (!resposta.ok) {
    throw new Error(
      dados.erro ||
      dados.mensagem ||
      `Erro na comunicação com o servidor (${resposta.status}).`
    );
  }

  return dados;
}

// Autenticação
export function fazerLogin(usuario, senha, guiche) {
  return api('/api/login', {
    method: 'POST',
    body: JSON.stringify({ usuario, senha, guiche }),
  });
}

export function fazerLogout() {
  return api('/api/logout', {
    method: 'POST',
  });
}

export function buscarUsuarioAtual() {
  return api('/api/auth/me');
}

// Cadastro de usuários (gestor)
export function cadastrarUsuario(dados) {
  return api('/api/usuarios', {
    method: 'POST',
    body: JSON.stringify(dados),
  });
}

// Atendimento
export function buscarAtendimento() {
  return api('/api/atendimento');
}

export function chamarSenha() {
  return api('/api/atendimento/chamar-proxima', {
    method: 'PATCH',
  });
}

export function chamarNovamente() {
  return api('/api/atendimento/chamar-novamente', {
    method: 'PATCH',
  });
}

export function registrarNaoComparecimento() {
  return api('/api/atendimento/nao-compareceu', {
    method: 'PATCH',
  });
}

export function iniciarAtendimento() {
  return api('/api/atendimento/iniciar', {
    method: 'PATCH',
  });
}

export function finalizarAtendimento() {
  return api('/api/atendimento/finalizar', {
    method: 'PATCH',
  });
}

// Emissão pública de senhas
export function emitirSenha(dados) {
  return api('/api/senhas', {
    method: 'POST',
    body: JSON.stringify({
      name: dados.name,
      type: dados.type,
      priority: dados.priority,
    }),
  });
}

// Painel público
export function buscarPainel() {
  return api('/api/painel');
}
