# NassauTickets

Sistema web de gerenciamento de tickets para organização e controle de atendimento em laboratório clínico.

O NassauTickets tem como objetivo organizar a emissão de senhas, o gerenciamento da fila, a chamada dos pacientes e o registro dos atendimentos realizados, contribuindo para um fluxo de atendimento mais organizado, eficiente e transparente.

**Repositório:** https://github.com/EllenSalgado2028/nassauTickets  
**Branch principal:** `main`  
**Branch de desenvolvimento:** `dev`

---

## 1. Equipe do projeto

| Integrante | Função | Responsabilidade |
|---|---|---|
| Adrienne Ellen Salgado | Scrum Master | Organização da equipe, acompanhamento das atividades, revisão, integração e entrega do projeto. |
| Evelyn Aline Nunes Mineo | Documentadora | Elaboração e organização da documentação do projeto. |
| Mateus Enrique | Desenvolvedor — Interface | Desenvolvimento e organização da interface do sistema. |
| Marcus Vinícios Souza de Pablo | Documentador | Apoio na elaboração e manutenção da documentação. |
| Flávio José Rêgo da Silva Júnior | Desenvolvedor — Lógica | Desenvolvimento da lógica e funcionalidades do sistema. |
| Roberto Salgado da Silva Júnior | Testador | Verificação das funcionalidades e identificação de possíveis erros. |

---

## 2. Tecnologias utilizadas

### Front-end
- React
- JavaScript
- Vite
- HTML
- CSS

### Back-end
- Python
- Flask
- Flask-CORS

### Banco de dados
- SQLite

### Ferramentas de desenvolvimento
- Visual Studio Code
- Git
- GitHub
- Node.js e npm
- Python e pip

---

## 3. Pré-requisitos

Para executar o projeto, é necessário ter instalado:

- Python compatível com as dependências do projeto.
- Node.js e npm.
- Git (opcional, caso o projeto seja obtido por meio de clone).
- Visual Studio Code ou outro editor de código.

As dependências do back-end estão descritas em:

`backend/requirements.txt`

As dependências do front-end estão descritas em:

`frontend/package.json`

---

## 4. Como obter o projeto

Clone o repositório:

```bash
git clone https://github.com/EllenSalgado2028/nassauTickets.git
```

Entre na pasta do projeto:

```bash
cd nassauTickets
```

Para trabalhar com a versão de desenvolvimento:

```bash
git switch dev
```

---

## 5. Instalação das dependências

### 5.1. Back-end

Na pasta principal do projeto, crie e ative um ambiente virtual:

**Windows — PowerShell:**

```powershell
python -m venv backend/venv
```

Ative o ambiente:

```powershell
.\backend\venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
pip install -r backend/requirements.txt
```

### 5.2. Front-end

Abra outro terminal na pasta principal do projeto e entre na pasta `frontend`:

```bash
cd frontend
```

Instale as dependências:

```bash
npm install
```

---

## 6. Banco de dados

O projeto utiliza SQLite para armazenar os dados relacionados ao gerenciamento dos tickets e atendimentos.

O arquivo do banco de dados utilizado pelo sistema é:

`backend/nassau_tickets.db`

A conexão e as operações com o banco são realizadas por meio do módulo:

`backend/database.py`

O banco é utilizado pelo back-end para armazenar e consultar as informações necessárias ao funcionamento do sistema.

**Observação:** o arquivo do banco de dados utilizado durante o desenvolvimento pode conter dados locais. Não devem ser publicados dados pessoais de pacientes, credenciais ou informações reais e confidenciais.

---

## 7. Configuração do ambiente

O back-end utiliza as configurações necessárias para executar a aplicação Flask e realizar a comunicação com o banco de dados.

As dependências necessárias estão registradas no arquivo `backend/requirements.txt`.

Não devem ser incluídas no repositório senhas reais, credenciais privadas ou arquivos contendo informações sensíveis.

---

## 8. Como executar o sistema

Para utilizar o NassauTickets, é necessário iniciar o back-end e o front-end em terminais separados.

### 8.1. Iniciar o back-end

No terminal, estando na pasta principal do projeto, execute:

```bash
python backend/app.py
```

O servidor ficará disponível em:

`http://127.0.0.1:5000`

A rota de verificação de funcionamento é:

`http://127.0.0.1:5000/api/health`

### 8.2. Iniciar o front-end

Abra um segundo terminal, entre na pasta do projeto e execute:

```bash
cd frontend
npm run dev
```

O Vite disponibilizará o sistema no endereço:

`http://127.0.0.1:5173`

**Importante:** mantenha os dois terminais em execução enquanto estiver utilizando o sistema. O front-end realiza as requisições ao back-end para acessar as funcionalidades e os dados.

---

## 9. Funcionalidades do sistema

O NassauTickets foi desenvolvido para apoiar o gerenciamento do atendimento em laboratório clínico.

Entre as funcionalidades previstas e desenvolvidas ao longo do projeto estão:

- Emissão de senhas para os pacientes.
- Organização e gerenciamento da fila de atendimento.
- Identificação de atendimentos prioritários.
- Chamada de pacientes para atendimento.
- Possibilidade de chamar novamente um paciente.
- Registro de não comparecimento.
- Início e finalização do atendimento.
- Consulta e acompanhamento dos atendimentos.
- Histórico de atendimentos.
- Gerenciamento de usuários.
- Organização das informações para acompanhamento do fluxo de atendimento.

A disponibilidade de cada funcionalidade depende da implementação correspondente no código e de sua validação durante os testes.

---

## 10. Regras de negócio

O sistema considera regras relacionadas à organização do atendimento em laboratório clínico, incluindo:

- Organização das
