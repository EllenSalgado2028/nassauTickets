
import os
import json
import sqlite3
import requests

from datetime import datetime
from functools import wraps
from flask import Flask, jsonify, request, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

from database import conectar, inicializar_banco


app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "chave-temporaria-nassauTickets-desenvolvimento"
)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

CORS(app, supports_credentials=True)

# Garante que o banco esteja inicializado.
inicializar_banco()


# =========================================================
# FUNÇÕES AUXILIARES
# =========================================================

def agora():
    return datetime.now()


def horario_iso():
    return agora().isoformat(timespec="seconds")


def horario_funcionamento():
    hora = agora()
    return 7 <= hora.hour < 17


def exigir_login(funcao):
    @wraps(funcao)
    def verificar(*args, **kwargs):
        if "usuario_id" not in session:
            return jsonify({
                "erro": "É necessário fazer login para continuar."
            }), 401

        return funcao(*args, **kwargs)

    return verificar


def serializar_senha(registro):
    if registro is None:
        return None

    senha = dict(registro)

    senha["ultima_chamada"] = (
        senha.get("chamada2_em")
        or senha.get("chamada_em")
    )

    if senha.get("emitida_em"):
        senha["time"] = senha["emitida_em"][11:16]

    return senha


def buscar_atual(conexao, usuario_id):
    registro = conexao.execute("""
        SELECT *
        FROM senhas
        WHERE usuario_id = ?
          AND status IN (
              'CHAMADA',
              'CHAMADA_NOVAMENTE',
              'EM_ATENDIMENTO'
          )
        ORDER BY id DESC
        LIMIT 1
    """, (usuario_id,)).fetchone()

    return serializar_senha(registro)


def buscar_fila(conexao):
    registros = conexao.execute("""
        SELECT *
        FROM senhas
        WHERE status = 'AGUARDANDO'
        ORDER BY id ASC
    """).fetchall()

    return [serializar_senha(item) for item in registros]


def buscar_historico(conexao, usuario_id):
    registros = conexao.execute("""
        SELECT *
        FROM senhas
        WHERE usuario_id = ?
          AND status IN ('ATENDIDA', 'NAO_COMPARECEU')
        ORDER BY id DESC
        LIMIT 5
    """, (usuario_id,)).fetchall()

    return [
        serializar_senha(item)
        for item in reversed(registros)
    ]


def registrar_auditoria(
    conexao,
    acao,
    entidade,
    entidade_id=None,
    detalhes=None,
    usuario_id=None
):
    conexao.execute("""
        INSERT INTO auditoria (
            usuario_id,
            acao,
            entidade,
            entidade_id,
            detalhes
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        usuario_id,
        acao,
        entidade,
        entidade_id,
        json.dumps(detalhes, ensure_ascii=False)
        if detalhes is not None else None
    ))


def descartar_fila_encerrada(conexao):
    """
    Descarta senhas que ficaram aguardando após o encerramento
    do expediente ou que pertencem a dias anteriores.
    """

    momento = agora()

    if momento.hour >= 17:
        limite = momento.strftime("%Y-%m-%d")
    else:
        limite = momento.strftime("%Y-%m-%d")

    registros = conexao.execute("""
        SELECT id, ticket
        FROM senhas
        WHERE status = 'AGUARDANDO'
          AND SUBSTR(emitida_em, 1, 10) <= ?
    """, (limite,)).fetchall()

    for registro in registros:
        conexao.execute("""
            UPDATE senhas
            SET status = 'NAO_COMPARECEU',
                finalizado_em = ?
            WHERE id = ?
        """, (horario_iso(), registro["id"]))

        registrar_auditoria(
            conexao,
            "DESCARTE_ENCERRAMENTO_EXPEDIENTE",
            "senhas",
            registro["id"],
            {
                "ticket": registro["ticket"],
                "motivo": "Senha aguardando no encerramento do expediente."
            }
        )


def gerar_senha(conexao, prioridade):
    data = agora().strftime("%y%m%d")
    prefixo = f"{data}-{prioridade}"

    resultado = conexao.execute("""
        SELECT COALESCE(
            MAX(CAST(SUBSTR(ticket, 10) AS INTEGER)),
            0
        ) + 1 AS proximo
        FROM senhas
        WHERE ticket LIKE ?
    """, (prefixo + "%",)).fetchone()

    return f"{prefixo}{resultado['proximo']:03d}"


# =========================================================
# SEQUÊNCIA CÍCLICA DE PRIORIDADES
# =========================================================

def selecionar_proxima_senha(conexao):
    """
    Sequência:
    SP -> SE/SG -> SP -> SE/SG

    No segundo estágio, SE tem preferência sobre SG.
    """

    controle = conexao.execute("""
        SELECT proxima_etapa
        FROM controle_fila
        WHERE id = 1
    """).fetchone()

    etapa_atual = controle["proxima_etapa"]

    etapas = [
        "SP",
        "SEGUNDA",
        "SP",
        "SEGUNDA"
    ]

    for deslocamento in range(4):
        indice = (etapa_atual + deslocamento) % 4
        etapa = etapas[indice]

        if etapa == "SP":
            senha = conexao.execute("""
                SELECT *
                FROM senhas
                WHERE status = 'AGUARDANDO'
                  AND priority = 'SP'
                ORDER BY id ASC
                LIMIT 1
            """).fetchone()

        else:
            senha = conexao.execute("""
                SELECT *
                FROM senhas
                WHERE status = 'AGUARDANDO'
                  AND priority = 'SE'
                ORDER BY id ASC
                LIMIT 1
            """).fetchone()

            if senha is None:
                senha = conexao.execute("""
                    SELECT *
                    FROM senhas
                    WHERE status = 'AGUARDANDO'
                      AND priority = 'SG'
                    ORDER BY id ASC
                    LIMIT 1
                """).fetchone()

        if senha is not None:
            proxima_etapa = (indice + 1) % 4

            conexao.execute("""
                UPDATE controle_fila
                SET proxima_etapa = ?
                WHERE id = 1
            """, (proxima_etapa,))

            return senha

    return None


# =========================================================
# ROTAS PÚBLICAS
# =========================================================

@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "mensagem": "API NassauTickets em funcionamento"
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok"
    })


# =========================================================
# AUTENTICAÇÃO
# =========================================================

@app.route("/api/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}

    usuario = dados.get("usuario")
    senha = dados.get("senha")
    guiche = dados.get("guiche")

    if not usuario or not senha or not guiche:
        return jsonify({
            "erro": "Usuário, senha e guichê são obrigatórios."
        }), 400

    conexao = conectar()

    try:
        registro = conexao.execute("""
            SELECT *
            FROM usuarios
            WHERE usuario = ?
              AND ativo = 1
        """, (usuario.strip(),)).fetchone()

        if registro is None:
            return jsonify({
                "erro": "Usuário ou senha inválidos."
            }), 401

        if not check_password_hash(registro["senha_hash"], senha):
            return jsonify({
                "erro": "Usuário ou senha inválidos."
            }), 401

        session.clear()

        session["usuario_id"] = registro["id"]
        session["nome"] = registro["nome"]
        session["usuario"] = registro["usuario"]
        session["perfil"] = registro["perfil"]
        session["guiche"] = str(guiche).strip()

        return jsonify({
            "mensagem": "Login realizado com sucesso.",
            "usuario": {
                "id": registro["id"],
                "nome": registro["nome"],
                "usuario": registro["usuario"],
                "perfil": registro["perfil"],
                "guiche": session["guiche"]
            }
        })

    finally:
        conexao.close()


@app.route("/api/logout", methods=["POST"])
@exigir_login
def logout():
    session.clear()

    return jsonify({
        "mensagem": "Sessão encerrada com sucesso."
    })


@app.route("/api/auth/me", methods=["GET"])
@exigir_login
def usuario_logado():
    return jsonify({
        "usuario": {
            "id": session["usuario_id"],
            "nome": session["nome"],
            "usuario": session["usuario"],
            "perfil": session["perfil"],
            "guiche": session["guiche"]
        }
    })


# =========================================================
# CADASTRO DE USUÁRIOS
# =========================================================

@app.route("/api/usuarios", methods=["POST"])
@exigir_login
def cadastrar_usuario():
    if session["perfil"] != "GESTOR":
        return jsonify({
            "erro": "Apenas gestores podem cadastrar usuários."
        }), 403

    dados = request.get_json(silent=True) or {}

    nome = dados.get("nome")
    usuario = dados.get("usuario")
    senha = dados.get("senha")
    perfil = dados.get("perfil", "ATENDENTE")

    if not nome or not usuario or not senha:
        return jsonify({
            "erro": "Nome, usuário e senha são obrigatórios."
        }), 400

    if perfil not in ("ATENDENTE", "GESTOR"):
        return jsonify({
            "erro": "Perfil inválido."
        }), 400

    if len(senha) < 8:
        return jsonify({
            "erro": "A senha deve possuir pelo menos 8 caracteres."
        }), 400

    conexao = conectar()

    try:
        cursor = conexao.execute("""
            INSERT INTO usuarios (
                nome,
                usuario,
                senha_hash,
                perfil
            )
            VALUES (?, ?, ?, ?)
        """, (
            nome.strip(),
            usuario.strip(),
            generate_password_hash(senha),
            perfil
        ))

        registrar_auditoria(
            conexao,
            "CADASTRO_USUARIO",
            "usuarios",
            cursor.lastrowid,
            {"usuario": usuario, "perfil": perfil},
            session["usuario_id"]
        )

        conexao.commit()

        return jsonify({
            "mensagem": "Usuário cadastrado com sucesso.",
            "id": cursor.lastrowid
        }), 201

    except sqlite3.IntegrityError:
        conexao.rollback()

        return jsonify({
            "erro": "Esse nome de usuário já está cadastrado."
        }), 409

    finally:
        conexao.close()


# =========================================================
# ATENDIMENTO
# =========================================================

@app.route("/api/atendimento", methods=["GET"])
@exigir_login
def buscar_atendimento():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")
        descartar_fila_encerrada(conexao)
        conexao.commit()

        return jsonify({
            "current": buscar_atual(
                conexao,
                session["usuario_id"]
            ),
            "fila": buscar_fila(conexao),
            "historico": buscar_historico(
                conexao,
                session["usuario_id"]
            )
        })

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


@app.route("/api/senhas", methods=["GET"])
@exigir_login
def listar_senhas():
    conexao = conectar()

    try:
        return jsonify(buscar_fila(conexao))

    finally:
        conexao.close()


# =========================================================
# EMISSÃO DE SENHAS
# =========================================================

@app.route("/api/senhas", methods=["POST"])
def emitir_senha():
    dados = request.get_json(silent=True) or {}

    nome = dados.get("name")
    tipo = dados.get("type")
    prioridade = dados.get("priority", "SG")

    if not isinstance(nome, str) or not nome.strip():
        return jsonify({
            "erro": "Nome é obrigatório."
        }), 400

    if not isinstance(tipo, str) or not tipo.strip():
        return jsonify({
            "erro": "Tipo de atendimento é obrigatório."
        }), 400

    if prioridade not in ("SP", "SG", "SE"):
        return jsonify({
            "erro": "Prioridade inválida."
        }), 400

    if not horario_funcionamento():
        return jsonify({
            "erro": "A emissão de senhas funciona das 07h às 17h."
        }), 403

    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        ticket = gerar_senha(conexao, prioridade)
        data_emissao = horario_iso()

        cursor = conexao.execute("""
            INSERT INTO senhas (
                ticket,
                name,
                type,
                priority,
                status,
                emitida_em
            )
            VALUES (?, ?, ?, ?, 'AGUARDANDO', ?)
        """, (
            ticket,
            nome.strip(),
            tipo.strip(),
            prioridade,
            data_emissao
        ))

        senha_id = cursor.lastrowid

        registrar_auditoria(
            conexao,
            "EMISSAO_SENHA",
            "senhas",
            senha_id,
            {"ticket": ticket}
        )

        conexao.commit()

        registro = conexao.execute("""
            SELECT *
            FROM senhas
            WHERE id = ?
        """, (senha_id,)).fetchone()

        return jsonify(serializar_senha(registro)), 201

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


# =========================================================
# CHAMAR PRÓXIMA SENHA
# =========================================================

@app.route("/api/atendimento/chamar-proxima", methods=["PATCH"])
@exigir_login
def chamar_proxima():
    if not horario_funcionamento():
        return jsonify({
            "erro": "Novas chamadas são permitidas das 07h às 17h."
        }), 403

    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        usuario_id = session["usuario_id"]

        descartar_fila_encerrada(conexao)

        atual = buscar_atual(conexao, usuario_id)

        if atual:
            return jsonify({
                "erro": "Finalize ou encerre seu atendimento atual antes de chamar outra senha."
            }), 409

        senha = selecionar_proxima_senha(conexao)

        if senha is None:
            return jsonify({
                "erro": "Não existem senhas aguardando atendimento."
            }), 404

        horario = horario_iso()
        guiche = session["guiche"]

        conexao.execute("""
            UPDATE senhas
            SET status = 'CHAMADA',
                chamadas = 1,
                chamada_em = ?,
                usuario_id = ?,
                guiche = ?
            WHERE id = ?
        """, (
            horario,
            usuario_id,
            guiche,
            senha["id"]
        ))

        conexao.execute("""
            INSERT INTO chamadas (
                senha_id,
                numero_chamada,
                usuario_id,
                guiche,
                chamada_em
            )
            VALUES (?, 1, ?, ?, ?)
        """, (
            senha["id"],
            usuario_id,
            guiche,
            horario
        ))

        registrar_auditoria(
            conexao,
            "CHAMAR_SENHA",
            "senhas",
            senha["id"],
            {
                "ticket": senha["ticket"],
                "guiche": guiche,
                "numero_chamada": 1
            },
            usuario_id
        )

        conexao.commit()

        atualizada = conexao.execute("""
            SELECT *
            FROM senhas
            WHERE id = ?
        """, (senha["id"],)).fetchone()

        return jsonify(serializar_senha(atualizada))

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


# =========================================================
# CHAMAR NOVAMENTE
# =========================================================

@app.route("/api/atendimento/chamar-novamente", methods=["PATCH"])
@exigir_login
def chamar_novamente():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        usuario_id = session["usuario_id"]
        atual = buscar_atual(conexao, usuario_id)

        if atual is None:
            return jsonify({
                "erro": "Não há atendimento atual."
            }), 404

        if atual["status"] != "CHAMADA" or atual["chamadas"] != 1:
            return jsonify({
                "erro": "Esta senha não pode receber uma segunda chamada."
            }), 409

        horario = horario_iso()
        guiche = session["guiche"]

        conexao.execute("""
            UPDATE senhas
            SET status = 'CHAMADA_NOVAMENTE',
                chamadas = 2,
                chamada2_em = ?
            WHERE id = ?
        """, (
            horario,
            atual["id"]
        ))

        conexao.execute("""
            INSERT INTO chamadas (
                senha_id,
                numero_chamada,
                usuario_id,
                guiche,
                chamada_em
            )
            VALUES (?, 2, ?, ?, ?)
        """, (
            atual["id"],
            usuario_id,
            guiche,
            horario
        ))

        registrar_auditoria(
            conexao,
            "CHAMAR_NOVAMENTE",
            "senhas",
            atual["id"],
            {
                "ticket": atual["ticket"],
                "numero_chamada": 2,
                "guiche": guiche
            },
            usuario_id
        )

        conexao.commit()

        atualizada = conexao.execute("""
            SELECT *
            FROM senhas
            WHERE id = ?
        """, (atual["id"],)).fetchone()

        return jsonify(serializar_senha(atualizada))

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


# =========================================================
# NÃO COMPARECEU
# =========================================================

@app.route("/api/atendimento/nao-compareceu", methods=["PATCH"])
@exigir_login
def nao_compareceu():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        usuario_id = session["usuario_id"]
        atual = buscar_atual(conexao, usuario_id)

        if atual is None:
            return jsonify({
                "erro": "Não há atendimento atual."
            }), 404

        if (
            atual["status"] != "CHAMADA_NOVAMENTE"
            or atual["chamadas"] < 2
        ):
            return jsonify({
                "erro": "É necessário realizar duas chamadas antes de registrar a ausência."
            }), 409

        horario = horario_iso()

        conexao.execute("""
            UPDATE senhas
            SET status = 'NAO_COMPARECEU',
                finalizado_em = ?
            WHERE id = ?
        """, (
            horario,
            atual["id"]
        ))

        registrar_auditoria(
            conexao,
            "NAO_COMPARECEU",
            "senhas",
            atual["id"],
            {"ticket": atual["ticket"]},
            usuario_id
        )

        conexao.commit()

        return jsonify({
            "mensagem": "Não comparecimento registrado."
        })

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


# =========================================================
# INICIAR ATENDIMENTO
# =========================================================

@app.route("/api/atendimento/iniciar", methods=["PATCH"])
@exigir_login
def iniciar_atendimento():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        usuario_id = session["usuario_id"]
        atual = buscar_atual(conexao, usuario_id)

        if atual is None:
            return jsonify({
                "erro": "Não há senha chamada."
            }), 404

        if atual["status"] not in (
            "CHAMADA",
            "CHAMADA_NOVAMENTE"
        ):
            return jsonify({
                "erro": "Não é possível iniciar este atendimento."
            }), 409

        horario = horario_iso()

        conexao.execute("""
            UPDATE senhas
            SET status = 'EM_ATENDIMENTO',
                iniciado_em = ?
            WHERE id = ?
        """, (
            horario,
            atual["id"]
        ))

        registrar_auditoria(
            conexao,
            "INICIAR_ATENDIMENTO",
            "senhas",
            atual["id"],
            {"ticket": atual["ticket"]},
            usuario_id
        )

        conexao.commit()

        atualizada = conexao.execute("""
            SELECT *
            FROM senhas
            WHERE id = ?
        """, (atual["id"],)).fetchone()

        return jsonify(serializar_senha(atualizada))

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


# =========================================================
# FINALIZAR ATENDIMENTO
# =========================================================

@app.route("/api/atendimento/finalizar", methods=["PATCH"])
@exigir_login
def finalizar_atendimento():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        usuario_id = session["usuario_id"]
        atual = buscar_atual(conexao, usuario_id)

        if atual is None:
            return jsonify({
                "erro": "Não há atendimento em andamento."
            }), 404

        if atual["status"] != "EM_ATENDIMENTO":
            return jsonify({
                "erro": "O atendimento ainda não foi iniciado."
            }), 409

        horario = horario_iso()

        conexao.execute("""
            UPDATE senhas
            SET status = 'ATENDIDA',
                finalizado_em = ?
            WHERE id = ?
        """, (
            horario,
            atual["id"]
        ))

        registrar_auditoria(
            conexao,
            "FINALIZAR_ATENDIMENTO",
            "senhas",
            atual["id"],
            {
                "ticket": atual["ticket"],
                "guiche": session["guiche"]
            },
            usuario_id
        )

        conexao.commit()

        atualizada = conexao.execute("""
            SELECT *
            FROM senhas
            WHERE id = ?
        """, (atual["id"],)).fetchone()

        return jsonify({
            "mensagem": "Atendimento finalizado com sucesso.",
            "senha": serializar_senha(atualizada)
        })

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


# =========================================================
# PAINEL PÚBLICO
# =========================================================

@app.route("/api/painel", methods=["GET"])
def painel():
    conexao = conectar()

    try:
        registros = conexao.execute("""
            SELECT
                s.ticket,
                s.name,
                s.type,
                s.priority,
                c.guiche,
                c.chamada_em,
                c.numero_chamada
            FROM chamadas c
            INNER JOIN senhas s
                ON s.id = c.senha_id
            ORDER BY c.id DESC
            LIMIT 5
        """).fetchall()

        ultimas_chamadas = [
            dict(registro)
            for registro in registros
        ]

        return jsonify({
            "ultimas_chamadas": ultimas_chamadas
        })

    finally:
        conexao.close()


# =========================================================
# CONSULTA DE USUÁRIOS EXTERNOS
# =========================================================

@app.route("/api/usuarios-externos", methods=["GET"])
def usuarios_externos():
    try:
        resposta = requests.get(
            "https://jsonplaceholder.typicode.com/users",
            timeout=10
        )

        resposta.raise_for_status()

        return jsonify(resposta.json())

    except requests.RequestException:
        return jsonify({
            "erro": "Não foi possível consultar os usuários externos."
        }), 502


# =========================================================
# EXECUÇÃO DO SERVIDOR
# =========================================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
