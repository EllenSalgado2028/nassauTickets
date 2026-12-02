
import { useState } from 'react';
import { Activity, LockKeyhole, LogIn } from 'lucide-react';
import Input from '../../components/Input';
import Button from '../../components/Button';

export default function Login({ onLogin, loading, error }) {
  const [usuario, setUsuario] = useState('');
  const [senha, setSenha] = useState('');
  const [guiche, setGuiche] = useState('01');

  function enviar(event) {
    event.preventDefault();
    onLogin(usuario.trim(), senha, guiche.trim());
  }

  return (
    <div className="auth-page">
      <section className="auth-card">
        <div className="auth-brand">
          <span className="brand-mark">
            <Activity size={25} />
          </span>
          <span>
            nassau<span className="brand-light">Tickets</span>
          </span>
        </div>

        <div className="auth-heading">
          <span className="eyebrow">ÁREA DO COLABORADOR</span>
          <h1>Acesse sua conta</h1>
          <p>Entre para gerenciar os atendimentos do laboratório.</p>
        </div>

        {error && (
          <div className="auth-error" role="alert">
            {error}
          </div>
        )}

        <form onSubmit={enviar}>
          <Input
            label="Usuário"
            id="login-usuario"
            placeholder="Digite seu usuário"
            value={usuario}
            onChange={(event) => setUsuario(event.target.value)}
            autoComplete="username"
            required
          />

          <Input
            label="Senha"
            id="login-senha"
            type="password"
            placeholder="Digite sua senha"
            value={senha}
            onChange={(event) => setSenha(event.target.value)}
            autoComplete="current-password"
            required
          />

          <Input
            label="Guichê"
            id="login-guiche"
            placeholder="Ex.: 01"
            value={guiche}
            onChange={(event) => setGuiche(event.target.value)}
            required
          />

          <Button
            type="submit"
            loading={loading}
            disabled={!usuario.trim() || !senha || !guiche.trim()}
          >
            <LogIn size={16} />
            Entrar no sistema
          </Button>
        </form>

        <div className="auth-footer">
          <LockKeyhole size={14} />
          Acesso restrito aos colaboradores autorizados
        </div>
      </section>
    </div>
  );
}
