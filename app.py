"""
app.py — laboratório didático de SQL Injection em formulário de login.

ATENÇÃO: este código contém uma vulnerabilidade de SQL Injection DE PROPÓSITO,
reproduzindo o cenário clássico do laboratório da PortSwigger "SQL injection
vulnerability allowing login bypass". NÃO use este padrão de código
(concatenação de strings em SQL, senha em texto plano) em aplicações reais.

Execute 'python db.py' antes de rodar este arquivo, para criar o banco.
"""

import sqlite3
from flask import Flask, render_template, request

app = Flask(__name__)
DB_NAME = "lab.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/", methods=["GET"])
def index():
    """Exibe o formulário de login."""
    return render_template("login.html", mensagem=None, sucesso=None, query_executada=None)


@app.route("/login", methods=["POST"])
def login():
    """
    Rota vulnerável: autentica o usuário.

    A consulta é montada por concatenação de strings, exatamente como no
    laboratório original da PortSwigger, o que permite bypass de
    autenticação via SQL Injection. Exemplos de payloads clássicos no
    campo 'username' (o campo 'password' pode ficar em branco ou com
    qualquer valor):

        administrator'--
        administrator' OR '1'='1
        ' OR '1'='1'--
    """
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    conn = get_db_connection()
    cur = conn.cursor()

    # --- CONSULTA VULNERÁVEL (propositalmente) ---
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"

    usuario = None
    erro_sql = None
    try:
        cur.execute(query)
        usuario = cur.fetchone()
    except sqlite3.Error as e:
        # Em uma aplicação real, nunca exponha o erro de SQL ao usuário.
        # Aqui deixamos visível de propósito para fins didáticos.
        erro_sql = f"Erro SQL: {e}"
    finally:
        conn.close()

    if erro_sql:
        mensagem = erro_sql
        sucesso = False
    elif usuario:
        mensagem = f"Login realizado com sucesso como {usuario['username']}"
        sucesso = True
    else:
        mensagem = "Credenciais inválidas"
        sucesso = False

    return render_template(
        "login.html", mensagem=mensagem, sucesso=sucesso, query_executada=query
    )


if __name__ == "__main__":
    # debug=True apenas para fins de laboratório/estudo local.
    app.run(debug=True, port=5000)
