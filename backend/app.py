
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import requests
import json

from database import conectar, inicializar_banco


app = Flask(__name__)
CORS(app)

# Garante que as tabelas existam antes de iniciar a API.
inicializar_banco()


def agora():
    return datetime.now().isoformat()


def serializar_senha(registro):
    if registro is None:
        return None

    senha = dict(registro)

    # Mantém o nome do campo utilizado pela versão anterior
    # do backend e pela comunicação com o frontend.
    senha["ultima_chamada"] = senha.get("chamada_em")

    return senha


def buscar_atual(conexao):
    registro = conexao.execute("""
        SELECT *
        FROM senhas
        WHERE status IN ('CHAMADA', 'EM_ATENDIMENTO')
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    return serializar_senha(registro)


def buscar_fila(conexao):
    registros = conexao.execute("""
        SELECT *
        FROM senhas
        WHERE status = 'AGUARDANDO'
        ORDER BY id ASC
    """).fetchall()

    return [serializar_senha(item) for item in registros]


def buscar_historico(conexao):
    registros = conexao.execute("""
        SELECT *
        FROM senhas
        WHERE status IN ('FINALIZADO', 'NAO_COMPARECEU')
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    # Mantém a ordem cronológica: do mais antigo para o mais recente.
    return [serializar_senha(item) for item in reversed(registros)]


def registrar_auditoria(
    conexao,
    acao,
    entidade,
    entidade_id=None,
    detalhes=None
):
    conexao.execute("""
        INSERT INTO auditoria (
            acao,
            entidade,
            entidade_id,
            detalhes
        )
        VALUES (?, ?, ?, ?)
    """, (
        acao,
        entidade,
        entidade_id,
        json.dumps(detalhes, ensure_ascii=False)
        if detalhes is not None else None
    ))


def gerar_senha(conexao, prioridade):
    resultado = conexao.execute("""
        SELECT COALESCE(
            MAX(CAST(SUBSTR(ticket, 3) AS INTEGER)),
            0
        ) + 1 AS proximo
        FROM senhas
        WHERE ticket LIKE ?
    """, (prioridade + "%",)).fetchone()

    return f"{prioridade}{resultado['proximo']:03d}"


@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "mensagem": "API NassauTickets em funcionamento"
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/atendimento", methods=["GET"])
def buscar_atendimento():
    conexao = conectar()

    try:
        return jsonify({
            "current": buscar_atual(conexao),
            "fila": buscar_fila(conexao),
            "historico": buscar_historico(conexao)
        })

    finally:
        conexao.close()


@app.route("/api/senhas", methods=["GET"])
def listar_senhas():
    conexao = conectar()

    try:
        return jsonify(buscar_fila(conexao))

    finally:
        conexao.close()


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

    if prioridade not in ["SP", "SG", "SE"]:
        return jsonify({
            "erro": "Prioridade inválida."
        }), 400

    conexao = conectar()

    try:
        # Bloqueia temporariamente outras gravações para
        # evitar a geração simultânea de senhas repetidas.
        conexao.execute("BEGIN IMMEDIATE")

        ticket = gerar_senha(conexao, prioridade)
        data_emissao = agora()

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
            SELECT * FROM senhas WHERE id = ?
        """, (senha_id,)).fetchone()

        return jsonify(serializar_senha(registro)), 201

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


@app.route("/api/senhas/<ticket>/chamar", methods=["PATCH"])
def chamar_senha(ticket):
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        atual = buscar_atual(conexao)

        if atual:
            return (
                jsonify({
                    "erro": (
                        "Resolva o atendimento atual antes de "
                        "chamar outra senha."
                    )
                }),
                409
            )

        senha = conexao.execute("""
            SELECT * FROM senhas
            WHERE ticket = ? AND status = 'AGUARDANDO'
        """, (ticket,)).fetchone()

        if senha is None:
            return jsonify({
                "erro": "Senha não encontrada na fila."
            }), 404

        horario = agora()

        conexao.execute("""
            UPDATE senhas
            SET status = 'CHAMADA',
                chamadas = 1,
                chamada_em = ?
            WHERE id = ?
        """, (horario, senha["id"]))

        registrar_auditoria(
            conexao,
            "CHAMAR_SENHA",
            "senhas",
            senha["id"],
            {"ticket": ticket}
        )

        conexao.commit()

        atualizada = conexao.execute("""
            SELECT * FROM senhas WHERE id = ?
        """, (senha["id"],)).fetchone()

        return jsonify(serializar_senha(atualizada))

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


@app.route("/api/atendimento/chamar-novamente", methods=["PATCH"])
def chamar_novamente():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        atual = buscar_atual(conexao)

        if not atual:
            return jsonify({
                "erro": "Não há atendimento atual."
            }), 404

        if atual["status"] != "CHAMADA":
            return jsonify({
                "erro": "A senha atual não pode ser chamada novamente."
            }), 409

        chamadas = atual["chamadas"] + 1
        horario = agora()

        if chamadas >= 3:
            conexao.execute("""
                UPDATE senhas
                SET status = 'NAO_COMPARECEU',
                    chamadas = ?,
                    chamada_em = ?,
                    finalizado_em = ?
                WHERE id = ?
            """, (
                chamadas,
                horario,
                horario,
                atual["id"]
            ))

            registrar_auditoria(
                conexao,
                "NAO_COMPARECEU",
                "senhas",
                atual["id"],
                {"ticket": atual["ticket"]}
            )

            conexao.commit()

            return jsonify({
                "mensagem": "Paciente registrado como não compareceu."
            })

        conexao.execute("""
            UPDATE senhas
            SET chamadas = ?,
                chamada_em = ?
            WHERE id = ?
        """, (
            chamadas,
            horario,
            atual["id"]
        ))

        registrar_auditoria(
            conexao,
            "CHAMAR_NOVAMENTE",
            "senhas",
            atual["id"],
            {"ticket": atual["ticket"], "chamadas": chamadas}
        )

        conexao.commit()

        atualizada = conexao.execute("""
            SELECT * FROM senhas WHERE id = ?
        """, (atual["id"],)).fetchone()

        return jsonify(serializar_senha(atualizada))

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


@app.route("/api/atendimento/nao-compareceu", methods=["PATCH"])
def nao_compareceu():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        atual = buscar_atual(conexao)

        if not atual:
            return jsonify({
                "erro": "Não há atendimento atual."
            }), 404

        horario = agora()

        conexao.execute("""
            UPDATE senhas
            SET status = 'NAO_COMPARECEU',
                finalizado_em = ?
            WHERE id = ?
        """, (horario, atual["id"]))

        registrar_auditoria(
            conexao,
            "NAO_COMPARECEU",
            "senhas",
            atual["id"],
            {"ticket": atual["ticket"]}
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


@app.route("/api/atendimento/iniciar", methods=["PATCH"])
def iniciar_atendimento():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        atual = buscar_atual(conexao)

        if not atual:
            return jsonify({
                "erro": "Não há senha chamada."
            }), 404

        if atual["status"] != "CHAMADA":
            return jsonify({
                "erro": "Não é possível iniciar este atendimento."
            }), 409

        horario = agora()

        conexao.execute("""
            UPDATE senhas
            SET status = 'EM_ATENDIMENTO',
                iniciado_em = ?
            WHERE id = ?
        """, (horario, atual["id"]))

        registrar_auditoria(
            conexao,
            "INICIAR_ATENDIMENTO",
            "senhas",
            atual["id"],
            {"ticket": atual["ticket"]}
        )

        conexao.commit()

        atualizada = conexao.execute("""
            SELECT * FROM senhas WHERE id = ?
        """, (atual["id"],)).fetchone()

        return jsonify(serializar_senha(atualizada))

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


@app.route("/api/atendimento/finalizar", methods=["PATCH"])
def finalizar_atendimento():
    conexao = conectar()

    try:
        conexao.execute("BEGIN IMMEDIATE")

        atual = buscar_atual(conexao)

        if not atual:
            return jsonify({
                "erro": "Não há atendimento em andamento."
            }), 404

        if atual["status"] != "EM_ATENDIMENTO":
            return jsonify({
                "erro": "O atendimento ainda não foi iniciado."
            }), 409

        horario = agora()

        conexao.execute("""
            UPDATE senhas
            SET status = 'FINALIZADO',
                finalizado_em = ?
            WHERE id = ?
        """, (horario, atual["id"]))

        registrar_auditoria(
            conexao,
            "FINALIZAR_ATENDIMENTO",
            "senhas",
            atual["id"],
            {"ticket": atual["ticket"]}
        )

        conexao.commit()

        return jsonify({
            "mensagem": "Atendimento finalizado com sucesso."
        })

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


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


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
