
import {
  Activity,
  ListOrdered,
  Ticket,
  FlaskConical,
  X,
  Users,
  LogOut,
} from 'lucide-react';

export default function Sidebar({
  page,
  open,
  onClose,
  usuario,
  onLogout,
}) {
  return (
    <>
      <button
        className={`menu-backdrop ${open ? 'visible' : ''}`}
        aria-label="Fechar menu"
        onClick={onClose}
      />

      <aside className={`sidebar ${open ? 'open' : ''}`}>
        <a
          href="#atendimento"
          className="brand"
          onClick={onClose}
        >
          <span className="brand-mark">
            <Activity size={23} />
          </span>
          <span>
            nassau<span className="brand-light">Tickets</span>
          </span>
        </a>

        <button
          className="mobile-close icon-button"
          aria-label="Fechar menu"
          onClick={onClose}
        >
          <X size={20} />
        </button>

        <div className="workspace-label">
          CONTROLE DE ATENDIMENTO
        </div>

        <nav aria-label="Navegação principal">
          <a
            onClick={onClose}
            href="#atendimento"
            className={page === 'atendimento' ? 'selected' : ''}
            aria-current={page === 'atendimento' ? 'page' : undefined}
          >
            <ListOrdered size={19} />
            Atendimento
          </a>

          <a
            onClick={onClose}
            href="#emissao"
            className={page === 'emissao' ? 'selected' : ''}
            aria-current={page === 'emissao' ? 'page' : undefined}
          >
            <Ticket size={19} />
            Emissão de senha
          </a>

          {usuario?.perfil === 'GESTOR' && (
            <a
              onClick={onClose}
              href="#usuarios"
              className={page === 'usuarios' ? 'selected' : ''}
              aria-current={page === 'usuarios' ? 'page' : undefined}
            >
              <Users size={19} />
              Usuários
            </a>
          )}
        </nav>

        <div className="sidebar-bottom">
          <FlaskConical size={18} />
          <div>
            <strong>Laboratório de análises</strong>
            <span>Unidade Nassau</span>
          </div>
        </div>

        <button
          type="button"
          className="sidebar-logout"
          onClick={onLogout}
        >
          <LogOut size={18} />
          Sair do sistema
        </button>
      </aside>
    </>
  );
}
