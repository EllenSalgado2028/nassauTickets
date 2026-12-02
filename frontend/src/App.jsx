
import { useEffect, useState } from 'react';
import Login from './pages/Login';
import Atendimento from './pages/Atendimento';
import EmissaoSenha from './pages/EmissaoSenha';
import Usuarios from './pages/Usuarios';
import MainLayout from './layouts/MainLayout';

import {
  fazerLogin,
  fazerLogout,
  buscarUsuarioAtual,
} from './services/ticketService';

function obterPagina() {
  const hash = window.location.hash.replace('#', '');

  return ['atendimento', 'emissao', 'usuarios', 'login'].includes(hash)
    ? hash
    : 'atendimento';
}

export default function App() {
  const [usuario, setUsuario] = useState(null);
  const [carregando, setCarregando] = useState(true);
  const [entrando, setEntrando] = useState(false);
  const [erro, setErro] = useState('');
  const [pagina, setPagina] = useState(obterPagina);

  useEffect(() => {
    let ativo = true;

    async function verificarSessao() {
      try {
        const resposta = await Promise.race([
          buscarUsuarioAtual(),
          new Promise((_, reject) =>
            setTimeout(() => reject(new Error('Tempo esgotado')), 5000)
          ),
        ]);

        if (ativo) {
          setUsuario(resposta.usuario);
        }
      } catch {
        if (ativo) {
          setUsuario(null);
        }
      } finally {
        if (ativo) {
          setCarregando(false);
        }
      }
    }

    verificarSessao();

    return () => {
      ativo = false;
    };
  }, []);

  useEffect(() => {
    function navegar() {
      setPagina(obterPagina());
      window.scrollTo(0, 0);
    }

    window.addEventListener('hashchange', navegar);

    return () => {
      window.removeEventListener('hashchange', navegar);
    };
  }, []);

  useEffect(() => {
    const titulos = {
      atendimento: 'Atendimento',
      emissao: 'Emissao de senha',
      usuarios: 'Usuarios',
      login: 'Login',
    };

    document.title = `nassauTickets | ${titulos[pagina]}`;
  }, [pagina]);

  async function entrar(nomeUsuario, senha, guiche) {
    setErro('');
    setEntrando(true);

    try {
      const resposta = await fazerLogin(nomeUsuario, senha, guiche);

      setUsuario(resposta.usuario);
      setPagina('atendimento');
      window.location.hash = '#atendimento';
    } catch (error) {
      setErro(error.message || 'Nao foi possivel entrar.');
    } finally {
      setEntrando(false);
    }
  }

  async function sair() {
    try {
      await fazerLogout();
    } catch (error) {
      console.error('Erro ao encerrar sessao:', error);
    } finally {
      setUsuario(null);
      setPagina('login');
      window.location.hash = '#login';
    }
  }

  if (carregando) {
    return (
      <div className="auth-loading">
        Verificando acesso...
      </div>
    );
  }

  if (pagina === 'emissao') {
    return usuario ? (
      <MainLayout page="emissao" usuario={usuario} onLogout={sair}>
        <EmissaoSenha />
      </MainLayout>
    ) : (
      <EmissaoSenha />
    );
  }

  if (!usuario || pagina === 'login') {
    return (
      <Login
        onLogin={entrar}
        loading={entrando}
        error={erro}
      />
    );
  }

  const paginaPermitida =
    pagina === 'usuarios' && usuario.perfil !== 'GESTOR'
      ? 'atendimento'
      : pagina;

  const conteudo =
    paginaPermitida === 'usuarios'
      ? <Usuarios />
      : <Atendimento />;

  return (
    <MainLayout
      page={paginaPermitida}
      usuario={usuario}
      onLogout={sair}
    >
      {conteudo}
    </MainLayout>
  );
}
