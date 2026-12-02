
import { useState, useEffect } from 'react';
import {
  Ticket,
  Users,
  UserRound,
  ArrowRight,
  Volume2,
  Play,
  Check,
  Clock3,
  RotateCcw,
  UserX,
} from 'lucide-react';

import Card from '../../components/Card';
import Button from '../../components/Button';
import PriorityBadge from '../../components/PriorityBadge';
import StatusBadge from '../../components/StatusBadge';
import Table from '../../components/Table';
import PatientQueue from '../../components/PatientQueue';
import EmptyState from '../../components/EmptyState';

import {
  buscarAtendimento,
  chamarSenha,
  chamarNovamente,
  registrarNaoComparecimento,
  iniciarAtendimento,
  finalizarAtendimento,
} from '../../services/ticketService';

export default function Atendimento() {
  const [current, setCurrent] = useState(null);
  const [fila, setFila] = useState([]);
  const [historico, setHistorico] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [processing, setProcessing] = useState(false);

  async function atualizar() {
    const dados = await buscarAtendimento();

    setCurrent(dados.current || null);
    setFila(dados.fila || []);
    setHistorico(dados.historico || []);
  }

  async function carregar() {
    setLoading(true);
    setError('');

    try {
      await atualizar();
    } catch (e) {
      setError(e.message || 'Verifique a conexão com o servidor.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    carregar();
  }, []);

  async function agir(acao, mensagem) {
    if (processing) return;

    setProcessing(true);
    setNotice('');

    try {
      await acao();
      await atualizar();
      setNotice(mensagem);
    } catch (e) {
      setNotice(`Erro: ${e.message || 'Não foi possível concluir a ação.'}`);
    } finally {
      setProcessing(false);
    }
  }

  if (loading) {
    return (
      <EmptyState
        title="Carregando atendimento..."
        description="Aguarde um instante."
      />
    );
  }

  if (error) {
    return (
      <>
        <EmptyState
          title="Não foi possível carregar"
          description={error}
        />
        <Button onClick={carregar}>Tentar novamente</Button>
      </>
    );
  }

  const podeIniciar =
    current &&
    ['CHAMADA', 'CHAMADA_NOVAMENTE'].includes(current.status);

  return (
    <>
      <div className="page-heading">
        <div>
          <div className="eyebrow">RECEPÇÃO DO LABORATÓRIO</div>
          <h1>Atendimento</h1>
          <p>Acompanhe a fila e organize o atendimento dos pacientes.</p>
        </div>

        <a className="button button-primary" href="#emissao">
          <Ticket size={17} />
          Emitir nova senha
        </a>
      </div>

      <div className="summary-grid">
        <Card
          title="Senha atual"
          value={current?.ticket || '—'}
          icon={Ticket}
          detail={
            current
              ? <PriorityBadge value={current.priority} />
              : 'Nenhuma senha chamada'
          }
        />

        <Card
          title="Próxima senha"
          value={fila[0]?.ticket || '—'}
          icon={ArrowRight}
          detail={
            fila[0]
              ? `${fila[0].name} · ${fila[0].type}`
              : 'Fila vazia'
          }
        />

        <Card
          title="Paciente em atendimento"
          value={
            current?.status === 'EM_ATENDIMENTO'
              ? current.name
              : '—'
          }
          icon={UserRound}
          detail={
            current?.status === 'EM_ATENDIMENTO'
              ? current.type
              : 'Nenhum atendimento iniciado'
          }
          className="patient-summary"
        />

        <Card
          title="Pacientes aguardando"
          value={fila.length}
          icon={Users}
          detail="Na fila de atendimento"
        />
      </div>

      <section className="current-panel">
        {current ? (
          <>
            <div className="current-info">
              <div className="current-icon">
                <Volume2 size={21} />
              </div>

              <div>
                <div className="current-title">
                  Atendimento atual
                  <StatusBadge value={current.status} />
                </div>

                <p>
                  <strong>{current.ticket}</strong>
                  <span className="separator">/</span>
                  {current.name}
                  <span className="current-type"> · {current.type}</span>
                </p>
              </div>
            </div>

            <div className="current-actions">
              {current.status === 'CHAMADA' && (
                <Button
                  variant="secondary"
                  disabled={processing}
                  onClick={() =>
                    agir(
                      chamarNovamente,
                      'Segunda chamada realizada.'
                    )
                  }
                >
                  <RotateCcw size={16} />
                  Chamar novamente
                </Button>
              )}

              {current.status === 'CHAMADA_NOVAMENTE' && (
                <Button
                  variant="danger"
                  disabled={processing}
                  onClick={() =>
                    agir(
                      registrarNaoComparecimento,
                      'Não comparecimento registrado.'
                    )
                  }
                >
                  <UserX size={16} />
                  Não compareceu
                </Button>
              )}

              {podeIniciar && (
                <Button
                  disabled={processing}
                  onClick={() =>
                    agir(
                      iniciarAtendimento,
                      'Atendimento iniciado.'
                    )
                  }
                >
                  <Play size={15} />
                  Iniciar atendimento
                </Button>
              )}

              {current.status === 'EM_ATENDIMENTO' && (
                <Button
                  variant="secondary"
                  disabled={processing}
                  onClick={() =>
                    agir(
                      finalizarAtendimento,
                      'Atendimento finalizado com sucesso.'
                    )
                  }
                >
                  <Check size={17} />
                  Finalizar atendimento
                </Button>
              )}
            </div>
          </>
        ) : (
          <>
            <div className="current-info">
              <div className="current-icon">
                <Volume2 size={21} />
              </div>

              <div>
                <div className="current-title">
                  Nenhum atendimento atual
                </div>
                <p>Você pode chamar a próxima senha da fila.</p>
              </div>
            </div>

            <div className="current-actions">
              <Button
                disabled={processing || fila.length === 0}
                onClick={() =>
                  agir(
                    chamarSenha,
                    'Próxima senha chamada com sucesso.'
                  )
                }
              >
                <Volume2 size={16} />
                Chamar próxima
              </Button>
            </div>
          </>
        )}
      </section>

      {notice && (
        <div className="notice" role="status">
          <Check size={16} />
          {notice}
        </div>
      )}

      <PatientQueue patients={fila} />

      <section className="panel history-panel">
        <div className="section-heading">
          <div>
            <h2>
              <Clock3 size={18} />
              Histórico de atendimentos
            </h2>
            <p>Últimos atendimentos finalizados nesta unidade.</p>
          </div>

          <span className="subtle-label">Hoje</span>
        </div>

        <Table
          rows={historico}
          label="Histórico de atendimentos"
          history
        />
      </section>
    </>
  );
}
