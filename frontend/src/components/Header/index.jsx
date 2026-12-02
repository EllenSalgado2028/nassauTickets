
import { Menu, ChevronRight } from 'lucide-react';

export default function Header({ page, onMenu, usuario }) {
  const nomePagina = page === 'usuarios'
    ? 'Usuários'
    : page === 'emissao'
      ? 'Emissão de senha'
      : 'Atendimento';

  const nome = usuario?.nome || 'Colaborador';
  const iniciais = nome
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((parte) => parte[0])
    .join('')
    .toUpperCase();

  return (
    <header className="header">
      <div className="breadcrumb">
        <button
          className="menu-toggle icon-button"
          onClick={onMenu}
          aria-label="Abrir menu"
        >
          <Menu size={21} />
        </button>

        <span>Recepção</span>
        <ChevronRight size={14} />
        <strong>{nomePagina}</strong>
      </div>

      <div className="header-user">
        <span className="avatar">{iniciais}</span>

        <div>
          <strong>{nome}</strong>
          <span>
            {usuario?.perfil === 'GESTOR' ? 'Gestor' : 'Atendente'}
            {' · Guichê '}
            {usuario?.guiche || '--'}
          </span>
        </div>
      </div>
    </header>
  );
}
