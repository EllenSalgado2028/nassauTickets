
import sqlite3
from pathlib import Path

# Localização do banco de dados
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "nassau_tickets.db"


def conectar():
    conexao = sqlite3.connect(DATABASE_PATH, timeout=10)
    conexao.row_factory = sqlite3.Row

    conexao.execute("PRAGMA foreign_keys = ON")
    conexao.execute("PRAGMA busy_timeout = 10000")

    return conexao


def inicializar_banco():
    conexao = conectar()

    try:
        conexao.execute("PRAGMA journal_mode = WAL")

        conexao.executescript("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                usuario TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL,
                perfil TEXT NOT NULL
                    CHECK (perfil IN ('ATENDENTE', 'GESTOR')),
                ativo INTEGER NOT NULL DEFAULT 1,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS senhas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                priority TEXT NOT NULL
                    CHECK (priority IN ('SP', 'SG', 'SE')),
                status TEXT NOT NULL DEFAULT 'AGUARDANDO'
                    CHECK (status IN (
                        'AGUARDANDO',
                        'CHAMADA',
                        'EM_ATENDIMENTO',
                        'FINALIZADO',
                        'NAO_COMPARECEU'
                    )),
                chamadas INTEGER NOT NULL DEFAULT 0,
                emitida_em TEXT NOT NULL,
                chamada_em TEXT,
                iniciado_em TEXT,
                finalizado_em TEXT
            );

            CREATE TABLE IF NOT EXISTS auditoria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                acao TEXT NOT NULL,
                entidade TEXT NOT NULL,
                entidade_id INTEGER,
                detalhes TEXT,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            );

            CREATE INDEX IF NOT EXISTS idx_senhas_status
                ON senhas(status);

            CREATE INDEX IF NOT EXISTS idx_senhas_prioridade
                ON senhas(priority);

            CREATE INDEX IF NOT EXISTS idx_senhas_emitida
                ON senhas(emitida_em);

            CREATE INDEX IF NOT EXISTS idx_auditoria_data
                ON auditoria(criado_em);
        """)

        conexao.commit()

    finally:
        conexao.close()


if __name__ == "__main__":
    inicializar_banco()
    print("Banco de dados inicializado com sucesso!")
    print(f"Arquivo: {DATABASE_PATH}")
