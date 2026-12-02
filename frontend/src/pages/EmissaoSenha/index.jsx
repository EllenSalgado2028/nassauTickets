
import { useState } from 'react';
import { Ticket, Check, UserRound, RotateCcw } from 'lucide-react';

import Input from '../../components/Input';
import Select from '../../components/Select';
import Button from '../../components/Button';
import PriorityBadge from '../../components/PriorityBadge';

import { emitirSenha } from '../../services/ticketService';
import { TIPOS } from '../../constants/senha';

const emptyForm = {
  name: '',
  type: '',
  priority: 'SG',
};

export default function EmissaoSenha() {
  const [form, setForm] = useState(emptyForm);
  const [ticket, setTicket] = useState(null);
  const [errors, setErrors] = useState({});
  const [sending, setSending] = useState(false);
  const [submitError, setSubmitError] = useState('');

  function atualizarCampo(campo, valor) {
    setForm((anterior) => ({
      ...anterior,
      [campo]: valor,
    }));

    setErrors((anterior) => ({
      ...anterior,
      [campo]: '',
    }));
  }

  async function emit(event) {
    event.preventDefault();

    const nextErrors = {
      name: !form.name.trim()
        ? 'Informe o nome do paciente.'
        : '',

      type: !form.type
        ? 'Selecione o tipo de atendimento.'
        : '',
    };

    setErrors(nextErrors);

    if (Object.values(nextErrors).some(Boolean)) {
      return;
    }

    setSending(true);
    setSubmitError('');
    setTicket(null);

    try {
      const resposta = await emitirSenha({
        name: form.name.trim(),
        type: form.type,
        priority: form.priority,
      });

      setTicket(resposta);
      setForm(emptyForm);
    } catch (error) {
      setSubmitError(error.message || 'Não foi possível emitir a senha. Tente novamente.');
    } finally {
      setSending(false);
    }
  }

  function limparFormulario() {
    setForm(emptyForm);
    setErrors({});
    setSubmitError('');
    setTicket(null);
  }

  return (
    <div className="public-emission">
      <div className="page-heading">
        <div>
          <div className="eyebrow">RECEPÇÃO DO LABORATÓRIO</div>
          <h1>Emissão de senha</h1>
          <p>
            Preencha os dados abaixo para gerar uma senha de atendimento.
          </p>
        </div>
      </div>

      <div className="emission-grid">
        <section className="panel form-panel">
          <div className="section-heading">
            <div>
              <h2>
                <UserRound size={18} />
                Dados do paciente
              </h2>
              <p>Informe os dados necessários para a emissão.</p>
            </div>
          </div>

          <form onSubmit={emit} noValidate>
            <Input
              id="patient-name"
              label="Nome do paciente"
              placeholder="Digite o nome completo"
              autoComplete="name"
              value={form.name}
              onChange={(event) => atualizarCampo('name', event.target.value)}
              error={errors.name}
              required
            />

            <Select
              id="service-type"
              label="Tipo de atendimento"
              required
              value={form.type}
              onChange={(event) => atualizarCampo('type', event.target.value)}
              error={errors.type}
              options={[
                { value: '', label: 'Selecionar atendimento' },
                { value: 'Coleta de exames', label: 'Coleta de exames' },
                { value: 'Exame laboratorial', label: 'Exame laboratorial' },
                { value: 'Retirada de resultados', label: 'Retirada de resultados' },
              ]}
            />

            <Select
              id="priority"
              label="Tipo de senha"
              required
              value={form.priority}
              onChange={(event) => atualizarCampo('priority', event.target.value)}
              options={Object.keys(TIPOS).map((value) => ({
                value,
                label: `${value} · ${TIPOS[value]}`,
              }))}
            />

            {submitError && (
              <div className="field-error" role="alert">
                {submitError}
              </div>
            )}

            <div className="form-actions">
              <Button
                type="button"
                variant="secondary"
                onClick={limparFormulario}
              >
                <RotateCcw size={15} />
                Limpar
              </Button>

              <Button type="submit" loading={sending}>
                <Ticket size={17} />
                Emitir senha
              </Button>
            </div>
          </form>
        </section>

        <section
          className={`panel generated-panel ${ticket ? 'has-ticket' : ''}`}
          aria-live="polite"
        >
          <div className="section-heading">
            <div>
              <h2>
                <Ticket size={18} />
                Senha gerada
              </h2>
              <p>
                {ticket
                  ? 'Senha emitida com sucesso.'
                  : 'A senha aparecerá aqui após a emissão.'}
              </p>
            </div>
          </div>

          {ticket ? (
            <div className="ticket-preview">
              <span className="ticket-label">SENHA DE ATENDIMENTO</span>

              <strong className="generated-number">
                {ticket.ticket}
              </strong>

              <span className="ticket-unit">
                Laboratório · Unidade Nassau
              </span>

              <dl>
                <div>
                  <dt>Paciente</dt>
                  <dd>{ticket.name}</dd>
                </div>

                <div>
                  <dt>Tipo de atendimento</dt>
                  <dd>{ticket.type}</dd>
                </div>

                <div>
                  <dt>Tipo de senha</dt>
                  <dd>
                    <PriorityBadge value={ticket.priority} />
                  </dd>
                </div>
              </dl>

              <div className="ticket-success">
                <Check size={16} />
                Senha emitida com sucesso
              </div>
            </div>
          ) : (
            <div className="ticket-placeholder">
              <span className="placeholder-icon">
                <Ticket size={30} />
              </span>

              <strong>Pronto para um novo atendimento</strong>

              <p>
                Preencha os dados ao lado.
                A prévia da senha será exibida neste espaço.
              </p>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
