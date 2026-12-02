### 3.2. Configurar o backend

No terminal, acessar a pasta do backend:

```powershell
cd backend
```

Criar o ambiente virtual:

```powershell
py -3.12 -m venv venv
```

Ativar o ambiente virtual:

```powershell
.\venv\Scripts\Activate.ps1
```

Instalar as dependências:

```powershell
python -m pip install -r requirements.txt
```

### 3.5. Iniciar o backend

Com o terminal dentro da pasta `backend` e o ambiente virtual ativado, executar:

```powershell
python app.py
```

O servidor disponibiliza a API em:

```text
http://127.0.0.1:5000
```

Endpoint para verificar o funcionamento:

```text
http://127.0.0.1:5000/api/health
```

### 3.6. Iniciar o frontend

O frontend deve ser iniciado em um segundo terminal, mantendo o backend em execução.

Acessar a pasta do frontend:

```powershell
cd frontend
```

Instalar as dependências:

```powershell
npm install
```

Iniciar o servidor de desenvolvimento:

```powershell
npm run dev
```

A aplicação ficará disponível em:

```text
http://127.0.0.1:5173
```

**Importante:** o backend e o frontend precisam permanecer em execução simultaneamente. O backend fornece os serviços da API, enquanto o frontend apresenta a interface visual do sistema, incluindo seus estilos CSS.
