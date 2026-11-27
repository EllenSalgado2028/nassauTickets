
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import requests

app = Flask(__name__)
CORS(app)

# Dados temporários: nesta primeira versão ficam na memória.
fila = [
    {
        "ticket": "SG001",
        "name": "Maria Santos",
        "type": "Exame de sangue",
        "priority": "SG",
        "status": "AGUARDANDO"
    },
    {
        "ticket": "SP001",
        "name": "Pedro Lima",
        "type": "Consulta",
        "priority": "SP",
        "status": "AGUARDANDO"
    }
]

current = None
historico = []
contadores = {"SP": 1, "SG": 1, "SE": 0}


def gerar_senha(prioridade):
    contadores[prioridade] += 1
    return f"{prioridade}{contadores[prioridade]:03d}"


def registrar_historico(atendimento, status):
    registro = atendimento.copy()
    registro["status"] = status
    registro["finalizado_em"] = datetime.now().isoformat()
    historico.append(registro)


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
    return jsonify({
        "current": current,
        "fila": fila,
        "historico": historico[-5:]
    })


@app.route("/api/senhas", methods=["GET"])
def listar_senhas():
    return jsonify(fila)


@app.route("/api/senhas", methods=["POST"])
def emitir_senha():
    dados = request.get_json(silent=True) or {}

    nome = dados.get("name")
    tipo = dados.get("type")
    prioridade = dados.get("priority", "SG")

    if not nome or not tipo:
        return jsonify({"erro": "Nome e tipo são obrigatórios."}), 400

    if prioridade not in ["SP", "SG", "SE"]:
        return jsonify({"erro": "Prioridade inválida."}), 400

    senha = {
        "ticket": gerar_senha(prioridade),
        "name": nome,
        "type": tipo,
        "priority": prioridade,
        "status": "AGUARDANDO"
    }

    fila.append(senha)

    return jsonify(senha), 201


@app.route("/api/senhas/<ticket>/chamar", methods=["PATCH"])
def chamar_senha(ticket):
    global current

    if current and current["status"] == "EM_ATENDIMENTO":
        return jsonify({
            "erro": "Finalize o atendimento atual antes de chamar outra senha."
        }), 409

    senha = next(
        (item for item in fila if item["ticket"] == ticket),
        None
    )

    if senha is None:
        return jsonify({"erro": "Senha não encontrada."}), 404

    if current:
        registrar_historico(current, current["status"])

    fila.remove(senha)

    senha["status"] = "CHAMADA"
    senha["chamadas"] = 1
    senha["ultima_chamada"] = datetime.now().isoformat()

    current = senha

    return jsonify(current)


@app.route("/api/atendimento/chamar-novamente", methods=["PATCH"])
def chamar_novamente():
    if not current:
        return jsonify({"erro": "Não há atendimento atual."}), 404

    if current["status"] != "CHAMADA":
        return jsonify({"erro": "A senha atual não pode ser chamada novamente."}), 409

    current["chamadas"] = current.get("chamadas", 1) + 1
    current["ultima_chamada"] = datetime.now().isoformat()

    if current["chamadas"] >= 3:
        registrar_historico(current, "NAO_COMPARECEU")
        current.clear()
        return jsonify({
            "mensagem": "Paciente registrado como não compareceu."
        })

    return jsonify(current)


@app.route("/api/atendimento/nao-compareceu", methods=["PATCH"])
def nao_compareceu():
    global current

    if not current:
        return jsonify({"erro": "Não há atendimento atual."}), 404

    registrar_historico(current, "NAO_COMPARECEU")
    current = None

    return jsonify({"mensagem": "Não comparecimento registrado."})


@app.route("/api/atendimento/iniciar", methods=["PATCH"])
def iniciar_atendimento():
    if not current:
        return jsonify({"erro": "Não há senha chamada."}), 404

    if current["status"] != "CHAMADA":
        return jsonify({"erro": "Não é possível iniciar este atendimento."}), 409

    current["status"] = "EM_ATENDIMENTO"
    current["iniciado_em"] = datetime.now().isoformat()

    return jsonify(current)


@app.route("/api/atendimento/finalizar", methods=["PATCH"])
def finalizar_atendimento():
    global current

    if not current:
        return jsonify({"erro": "Não há atendimento em andamento."}), 404

    if current["status"] != "EM_ATENDIMENTO":
        return jsonify({"erro": "O atendimento ainda não foi iniciado."}), 409

    registrar_historico(current, "FINALIZADO")
    current = None

    return jsonify({"mensagem": "Atendimento finalizado com sucesso."})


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
    app.run(host="127.0.0.1", port=5000, debug=True)
