
import { useState } from 'react';
import { UserPlus, CheckCircle2 } from 'lucide-react';
import Input from '../../components/Input';
import Button from '../../components/Button';
import { cadastrarUsuario } from '../../services/ticketService';

export default function Usuarios() {
  const [nome, setNome] = useState('');
  const [usuario, setUsuario] = useState('');
  const [senha, setSenha] = useState('');
  const [perfil, setPerfil] = useState('ATENDENTE');
  const [loading, setLoading] = useState(false);
  const [erro, setErro] = useState('');
  const [sucesso, setSucesso] = useState('');

  async function enviar(event) {
    event.preventDefault();
    setErro('');
    setSucesso('');
    setLoading(true);

    try {
      const resposta = await cadastrarUsuario({
        nome: nome.trim(),
        usuario: usuario.trim(),
        senha,
        perfil,
      });

      setSucesso(resposta.mensagem || 'Usuário cadastrado com sucesso.');
      setNome('');
      setUsuario('');
      setSenha('');
      setPerfil('ATENDENTE');
    } catch (error) {
      setErro(error.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="page-content">
      <div className="page-heading">
        <div>
          <span className="eyebrow">ADMINISTRAÇÃO</span>
          <h1>Cadastro de usuários</h1>
          <p>Cadastre colaboradores autorizados a acessar o sistema.</p>
        </div>
      </div>

      <div className="form-panel user-form-panel">
        <div className="panel-heading">
          <div>
            <h2>Novo colaborador</h2>
            <p>Preencha os dados de acesso do colaborador.</p>
          </div>
          <UserPlus size={22} />
        </div>

        {erro && <div className="auth-error form-message" role="alert">{erro}</div>}

        {sucesso && (
          <div className="auth-success form-message" role="status">
            <CheckCircle2 size={17} />
            {sucesso}
          </div>
        )}

        <form onSubmit={enviar}>
          <Input
            label="Nome completo"
            id="usuario-nome"
            placeholder="Digite o nome completo"
            value={nome}
            onChange={(event) => setNome(event.target.value)}
            required
          />

          <Input
            label="Nome de usuário"
            id="usuario-login"
            placeholder="Crie um nome de usuário"
            value={usuario}
            onChange={(event) => setUsuario(event.target.value)}
            required
          />

          <Input
            label="Senha"
            id="usuario-senha"
            type="password"
            placeholder="Mínimo de 8 caracteres"
            value={senha}
            onChange={(event) => setSenha(event.target.value)}
            minLength={8}
            required
          />

          <div className="field">
            <label htmlFor="usuario-perfil">Perfil de acesso</label>
            <select
              id="usuario-perfil"
              value={perfil}
              onChange={(event) => setPerfil(event.target.value)}
              required
            >
              <option value="ATENDENTE">Atendente</option>
              <option value="GESTOR">Gestor</option>
            </select>
          </div>

          <Button
            type="submit"
            loading={loading}
            disabled={!nome.trim() || !usuario.trim() || senha.length < 8}
          >
            <UserPlus size={16} />
            Cadastrar colaborador
          </Button>
        </form>
      </div>
    </section>
  );
}
