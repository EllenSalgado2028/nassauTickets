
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


def criar_tabela_senhas(conexao):
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS senhas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            priority TEXT NOT NULL
                CHECK (priority IN ('SP', 'SG', 'SE')),
            status TEXT NOT NULL DEFAULT 'AGUARDANDO'
                CHECK (status IN (
                    'EMITIDA',
                    'AGUARDANDO',
                    'CHAMADA',
                    'CHAMADA_NOVAMENTE',
                    'EM_ATENDIMENTO',
                    'ATENDIDA',
                    'NAO_COMPARECEU'
                )),
            chamadas INTEGER NOT NULL DEFAULT 0,
            emitida_em TEXT NOT NULL,
            chamada_em TEXT,
            chamada2_em TEXT,
            iniciado_em TEXT,
            finalizado_em TEXT,
            usuario_id INTEGER,
            guiche TEXT,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    """)


def atualizar_tabela_senhas(conexao):
    tabela = conexao.execute("""
        SELECT sql
        FROM sqlite_master
        WHERE type = 'table' AND name = 'senhas'
    """).fetchone()

    if tabela is None:
        criar_tabela_senhas(conexao)
        return

    estrutura = tabela["sql"] or ""

    estados_novos = [
        "EMITIDA",
        "CHAMADA_NOVAMENTE",
        "ATENDIDA"
    ]

    if all(estado in estrutura for estado in estados_novos):
        return

    # Preserva os registros da tabela antiga.
    conexao.execute("ALTER TABLE senhas RENAME TO senhas_antiga")

    criar_tabela_senhas(conexao)

    conexao.execute("""
        INSERT INTO senhas (
            id,
            ticket,
            name,
            type,
            priority,
            status,
            chamadas,
            emitida_em,
            chamada_em,
            iniciado_em,
            finalizado_em
        )
        SELECT
            id,
            ticket,
            name,
            type,
            priority,
            CASE status
                WHEN 'FINALIZADO' THEN 'ATENDIDA'
                ELSE status
            END,
            chamadas,
            emitida_em,
            chamada_em,
            iniciado_em,
            finalizado_em
        FROM senhas_antiga
    """)

    conexao.execute("DROP TABLE senhas_antiga")


def inicializar_banco():
    conexao = conectar()

    try:
        conexao.execute("PRAGMA journal_mode = WAL")
        conexao.execute("BEGIN IMMEDIATE")

        # Cadastro de usuários.
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                usuario TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL,
                perfil TEXT NOT NULL
                    CHECK (perfil IN ('ATENDENTE', 'GESTOR')),
                ativo INTEGER NOT NULL DEFAULT 1,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Criação ou atualização da tabela de senhas.
        atualizar_tabela_senhas(conexao)

        # Registro de auditoria.
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS auditoria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                acao TEXT NOT NULL,
                entidade TEXT NOT NULL,
                entidade_id INTEGER,
                detalhes TEXT,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        """)

        # Histórico de chamadas.
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS chamadas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                senha_id INTEGER NOT NULL,
                numero_chamada INTEGER NOT NULL,
                usuario_id INTEGER,
                guiche TEXT,
                chamada_em TEXT NOT NULL,
                FOREIGN KEY (senha_id) REFERENCES senhas(id),
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        """)

        # Controle da sequência cíclica de prioridades.
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS controle_fila (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                proxima_etapa INTEGER NOT NULL DEFAULT 0
                    CHECK (proxima_etapa BETWEEN 0 AND 3)
            )
        """)

        conexao.execute("""
            INSERT OR IGNORE INTO controle_fila (id, proxima_etapa)
            VALUES (1, 0)
        """)

        # Índices para melhorar as consultas.
        conexao.execute("""
            CREATE INDEX IF NOT EXISTS idx_senhas_status
            ON senhas(status)
        """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS idx_senhas_prioridade
            ON senhas(priority)
        """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS idx_senhas_emitida
            ON senhas(emitida_em)
        """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS idx_auditoria_data
            ON auditoria(criado_em)
        """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS idx_chamadas_senha
            ON chamadas(senha_id, numero_chamada)
        """)

        # Impede que o mesmo atendente tenha dois atendimentos ativos.
        conexao.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_senhas_usuario_ativo
            ON senhas(usuario_id)
            WHERE usuario_id IS NOT NULL
              AND status IN (
                  'CHAMADA',
                  'CHAMADA_NOVAMENTE',
                  'EM_ATENDIMENTO'
              )
        """)

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


if __name__ == "__main__":
    inicializar_banco()
    print("Banco de dados inicializado com sucesso!")
    print(f"Arquivo: {DATABASE_PATH}")
