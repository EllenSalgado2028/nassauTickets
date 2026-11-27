# NassauTickets

Sistema web de gerenciamento de tickets para organização e controle de atendimento em laboratório clínico.

O NassauTickets tem como objetivo organizar a emissão de senhas, o gerenciamento da fila, a chamada dos pacientes e o registro dos atendimentos realizados.

**Repositório:** https://github.com/EllenSalgado2028/nassauTickets  
**Branch de desenvolvimento:** `dev`

---

## 1. Tecnologias e versões

### Frontend

| Tecnologia | Versão |
|---|---|
| React | 19.x |
| React DOM | 19.x |
| Vite | 6.x |
| JavaScript | ES Modules |
| Lucide React | 0.468.0 |
| HTML5 | Padrão atual |
| CSS3 | Padrão atual |

### Backend

| Tecnologia | Versão |
|---|---|
| Python | 3.12 ou superior, conforme compatibilidade das dependências |
| Flask | Não fixada no requirements.txt |
| Flask-Cors | Não fixada no requirements.txt |
| Requests | Não fixada no requirements.txt |

### Banco de dados

| Tecnologia | Utilização |
|---|---|
| SQLite | Armazenamento dos dados do sistema |

**Observação:** as versões das dependências Python não estão fixadas no arquivo `requirements.txt`. Para maior reprodutibilidade, recomenda-se registrar as versões efetivamente utilizadas em uma próxima atualização.

---

## 2. Dependências e pré-requisitos

Para executar o projeto, são necessários:

- Windows 10 ou superior.
- Git.
- Python 3.12 ou superior, compatível com as dependências.
- Node.js e npm.
- Navegador atualizado.
- DB Browser for SQLite (opcional, para visualizar o banco de dados).

### Dependências do backend

Declaradas em `backend/requirements.txt`:

```text
Flask
Flask-Cors
requests
```

### Dependências do frontend

Declaradas em `frontend/package.json`:

**Dependências:**
- react
- react-dom
- lucide-react

**Dependências de desenvolvimento:**
- vite

O npm instala as dependências declaradas no `package.json` por meio do comando `npm install`.

---

## 3. Instalação e execução

### 3.1. Obter o projeto

```bash
git clone https://github.com/EllenSalgado2028/nassauTickets.git
cd nassauTickets
git checkout dev
```

### 3.2. Configurar o backend

Criar e ativar um ambiente virtual Python:

```powershell
cd backend
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
```

Instalar as dependências:

```powershell
python -m pip install -r requirements.txt
```

### 3.3. Banco de dados

O projeto utiliza SQLite para armazenar informações relacionadas a:

- Senhas e tickets.
- Usuários.
- Chamadas de atendimento.
- Auditoria.
- Controle da fila.

O banco de dados deve ser inicializado pelo módulo de banco de dados do backend.

**Atenção:** o arquivo de inicialização e a rotina de criação ou atualização das tabelas precisam estar presentes na versão do backend utilizada para executar o projeto. Não há um diretório de migrations independente documentado nesta versão.

### 3.4. Configuração de ambiente

O arquivo `.env.example` ainda não está disponibilizado nesta versão do repositório.

As configurações sensíveis, como a chave de sessão do Flask, devem ser definidas por variáveis de ambiente antes da execução em ambiente de produção.

Não utilizar chaves temporárias de desenvolvimento em ambientes reais.

### 3.5. Iniciar o backend

Após a disponibilização dos arquivos do backend e a instalação das dependências, executar na pasta principal do projeto:

```powershell
python backend/app.py
```

Endereço esperado da API:

```text
http://127.0.0.1:5000
```

Verificação de funcionamento:

```text
http://127.0.0.1:5000/api/health
```

Resposta esperada:

```json
{
  "mensagem": "API NassauTickets em funcionamento"
}
```

### 3.6. Configurar e iniciar o frontend

Abrir outro terminal:

```powershell
cd frontend
npm install
npm run dev
```

O Vite disponibiliza a aplicação localmente, normalmente em:

```text
http://127.0.0.1:5173
```

---

## 4. Usuários de teste e dados iniciais

O sistema prevê diferentes níveis de acesso:

| Perfil | Responsabilidade |
|---|---|
| Atendente | Realizar chamadas e registrar os atendimentos |
| Gestor | Acessar funcionalidades administrativas e gerenciar usuários |
| Paciente | Emitir senha pelo sistema, sem necessidade de autenticação |

**Credenciais de teste:** não há usuários e senhas de teste documentados nesta versão do projeto. Não devem ser utilizadas credenciais fictícias como se fossem contas cadastradas.

**Dados iniciais:** o banco utiliza tabelas para armazenar usuários, senhas, chamadas, auditoria e controle da fila. O procedimento de carga de usuários de demonstração ainda precisa ser documentado.

---

## 5. Como executar os testes

O repositório ainda não possui uma suíte de testes automatizados documentada.

### Verificação básica da API

Com o backend em execução, acessar:

```text
http://127.0.0.1:5000/api/health
```

A resposta esperada confirma que a API está em funcionamento.

### Verificação do frontend

Na pasta `frontend`, executar:

```powershell
npm run build
```

Esse comando verifica se o projeto frontend consegue gerar sua versão de produção.

**Testes automatizados de integração, regras de prioridade, concorrência e autenticação ainda precisam ser implementados e documentados.**

---

## 6. Documentação da API

A API utiliza Flask para disponibilizar os serviços do sistema.

Endpoint de verificação:

```text
GET /api/health
```

A documentação interativa via Swagger e a coleção de requisições do Postman ainda não estão disponibilizadas nesta versão.

As rotas da API devem ser documentadas em uma próxima atualização, incluindo:

- Método HTTP.
- Endereço da rota.
- Parâmetros de entrada.
- Dados de resposta.
- Regras de autenticação.
- Possíveis códigos de erro.

---

## 7. Diagramas e estratégia de concorrência

### 7.1. Fluxo de atendimento

O fluxo previsto para os tickets é:

```mermaid
flowchart TD
    A[Paciente solicita senha] --> B[Emissão do ticket]
    B --> C[Ticket aguardando]
    C --> D[Atendente chama próxima senha]
    D --> E{Paciente compareceu?}
    E -->|Sim| F[Iniciar atendimento]
    F --> G[Finalizar atendimento]
    E -->|Não| H[Repetir chamada]
    H --> I{Compareceu após repetição?}
    I -->|Sim| F
    I -->|Não| J[Registrar não comparecimento]
```

### 7.2. Estados dos tickets

Os estados definidos para o fluxo de atendimento são:

| Estado | Descrição |
|---|---|
| EMITIDA | Senha emitida |
| AGUARDANDO | Senha aguardando chamada |
| CHAMADA | Primeira chamada realizada |
| CHAMADA_NOVAMENTE | Segunda chamada realizada |
| EM_ATENDIMENTO | Atendimento iniciado |
| ATENDIDA | Atendimento finalizado |
| NAO_COMPARECEU | Paciente não compareceu |

### 7.3. Regras de prioridade

Os tipos de tickets são:

| Código | Tipo |
|---|---|
| SP | Atendimento prioritário |
| SG | Atendimento geral |
| SE | Retirada de resultados de exames |

A regra de alternância prevista é:

1. SP.
2. SE ou SG, com preferência para SE.
3. SP.
4. SE ou SG, com preferência para SE.

Quando uma categoria não possui tickets aguardando, a fila deve avançar para a próxima categoria disponível.

### 7.4. Estratégia de concorrência

O sistema utiliza SQLite como banco de dados.

Para evitar inconsistências no controle da fila, a implementação deve considerar:

- Transações no banco de dados.
- Controle de acesso simultâneo aos registros.
- Identificação do atendente responsável por cada atendimento.
- Identificação do guichê utilizado.
- Prevenção de atribuição simultânea do mesmo ticket a mais de um atendente.

A validação de concorrência com múltiplos atendentes simultâneos ainda precisa ser realizada por testes específicos.

---

## 8. Funcionalidades implementadas e pendentes

### Funcionalidades previstas no sistema

- Emissão de tickets.
- Classificação por prioridade.
- Organização da fila.
- Chamada de tickets.
- Repetição de chamada.
- Registro de não comparecimento.
- Início e finalização de atendimento.
- Identificação de atendentes.
- Exibição de painel com chamadas recentes.
- Registro de informações para auditoria.
- Armazenamento de dados em SQLite.

### Funcionalidades e entregas pendentes de validação ou documentação

- Arquivo `.env.example`.
- Cadastro documentado de usuários de demonstração.
- Dados iniciais para execução em sala.
- Documentação Swagger ou Postman.
- Testes automatizados.
- Testes de concorrência com múltiplos atendentes.
- Diagramas UML completos.
- Documentação de migrations e atualização do banco.
- Relatórios diários e mensais e documentação de auditoria.
- Validação completa da integração entre frontend e backend.

**Importante:** a presença de uma funcionalidade na lista de requisitos não significa, por si só, que ela esteja concluída e validada. Os itens pendentes devem ser confirmados antes da apresentação final.

---

## 9. Segurança e LGPD

O projeto considera aspectos de segurança e proteção de dados pessoais, incluindo:

- Controle de acesso por perfil.
- Proteção de credenciais por mecanismos de hash de senha.
- Registro de atividades para auditoria.
- Restrição do acesso às funcionalidades administrativas.
- Cuidados com o armazenamento de dados pessoais.

A conformidade integral com a Lei Geral de Proteção de Dados (LGPD) depende de validações adicionais de segurança, controle de acesso, retenção e tratamento de dados.

---

## 10. Estrutura do projeto

```text
nassauTickets/
├── backend/
│   ├── app.py
│   ├── database.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── docs/
└── README.md
```

---

## 11. Desenvolvimento

Projeto acadêmico desenvolvido como atividade do curso de Sistemas de Informação.

A branch `dev` é utilizada para desenvolvimento e atualização das funcionalidades antes da integração com a branch principal.

**Repositório GitHub:**  
https://github.com/EllenSalgado2028/nassauTickets

**Branch de desenvolvimento:** `dev`
