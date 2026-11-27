# NassauTickets

Sistema de gerenciamento de tickets para controle de atendimento em laboratório clínico.

O NassauTickets permite organizar a emissão de senhas, a fila de atendimento e o registro das atividades realizadas pelos atendentes.

## Tecnologias utilizadas

### Frontend
- React
- JavaScript
- Vite
- HTML
- CSS

### Backend
- Python
- Flask
- Flask-Cors
- Requests

### Banco de dados
- SQLite

## Estrutura do projeto

```text
nassauTickets/
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── requirements.txt
│   └── nassau_tickets.db
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

## Funcionalidades previstas

- Emissão de tickets para atendimento.
- Classificação de tickets por prioridade.
- Organização da fila de atendimento.
- Chamada e repetição de chamada de tickets.
- Registro de atendimento realizado.
- Registro de não comparecimento.
- Identificação de atendentes.
- Exibição de painel de chamadas.
- Registro de informações para auditoria.
- Armazenamento dos dados em banco SQLite.

## Tipos de tickets

| Código | Tipo |
|---|---|
| SP | Atendimento prioritário |
| SG | Atendimento geral |
| SE | Retirada de resultados de exames |

## Requisitos para execução

- Python 3.14 ou versão compatível com as dependências do projeto.
- Node.js e npm.
- Git.
- DB Browser for SQLite (opcional, para visualizar o banco de dados).

## Como executar o projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/EllenSalgado2028/nassauTickets.git
```

### 2. Acessar a branch de desenvolvimento

```bash
cd nassauTickets
git checkout dev
```

### 3. Configurar o backend

No terminal, acesse a pasta principal do projeto e execute:

```bash
py -3.14 -m pip install -r backend/requirements.txt
```

### 4. Iniciar o backend

```bash
py -3.14 backend/app.py
```

O backend será disponibilizado em:

```text
http://127.0.0.1:5000
```

### 5. Verificar a API

Acesse no navegador:

```text
http://127.0.0.1:5000/api/health
```

Resposta esperada:

```json
{
  "mensagem": "API NassauTickets em funcionamento"
}
```

### 6. Configurar o frontend

Abra outro terminal e acesse a pasta frontend:

```bash
cd frontend
```

Instale as dependências:

```bash
npm install
```

### 7. Iniciar o frontend

```bash
npm run dev
```

O Vite apresentará o endereço local para acessar a interface no navegador, normalmente:

```text
http://localhost:5173
```

## Banco de dados

O projeto utiliza SQLite.

O arquivo do banco de dados é criado na pasta backend:

```text
backend/nassau_tickets.db
```

As tabelas armazenam informações relacionadas a:

- Senhas e tickets.
- Usuários.
- Chamadas de atendimento.
- Auditoria.
- Controle da fila.

O banco pode ser visualizado utilizando o DB Browser for SQLite.

## Regras de atendimento

- A emissão e as chamadas de tickets devem respeitar o horário de funcionamento definido no projeto.
- O atendimento pode ser concluído após o encerramento do horário de emissão.
- O painel apresenta os últimos tickets chamados.
- O sistema registra as chamadas e os atendimentos realizados.
- O fluxo de prioridades segue as regras estabelecidas na especificação do projeto.

## Segurança e privacidade

O projeto considera princípios de segurança de software e proteção de dados pessoais, incluindo:

- Controle de acesso para atendentes.
- Registro de atividades de atendimento.
- Proteção de informações pessoais.
- Considerações relacionadas à Lei Geral de Proteção de Dados (LGPD).

## Desenvolvimento

O projeto está sendo desenvolvido como atividade acadêmica do curso de Sistemas de Informação.

A branch `dev` é utilizada para desenvolvimento e atualização das funcionalidades antes da integração com a branch principal.

## Repositório

GitHub: https://github.com/EllenSalgado2028/nassauTickets

Branch de desenvolvimento: `dev`
