"""
app_secure.py — mesma aplicação de login, mas CORRIGIDA contra SQL Injection.

Diferença em relação ao app.py vulnerável:
  - A query NÃO é montada por concatenação/f-string.
  - Os valores digitados pelo usuário (username e password) são passados
    separadamente, como parâmetros, usando '?' como placeholder. O driver
    sqlite3 cuida de tratá-los sempre como DADO, nunca como parte do
    comando SQL.

Isso impede payloads como "administrator'--" de comentar a checagem da
senha, porque o apóstrofo deixa de ter qualquer significado especial —
ele é buscado literalmente como parte do texto do username.

OBS: por simplicidade, este laboratório mantém a senha em texto plano no
banco, como no app.py original, para manter o foco exclusivamente na
correção do SQL Injection. Em uma aplicação real, senha NUNCA deve ser
armazenada em texto plano — o correto é guardar um hash gerado com uma
função própria para isso, como bcrypt ou argon2, e comparar hashes no
login, nunca o texto puro.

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
    return render_template("login.html", mensagem=None, sucesso=None, query_executada=None)


@app.route("/login", methods=["POST"])
def login():
    """
    Rota corrigida: usa consulta parametrizada.

    Tente os mesmos payloads que funcionavam no app.py vulnerável, por
    exemplo:

        administrator'--
        administrator' OR '1'='1

    Eles não vão mais causar bypass de autenticação — o apóstrofo é
    tratado como um caractere normal do texto buscado no campo username,
    e não como parte do comando SQL. O resultado será "Credenciais
    inválidas", porque não existe usuário com esse nome literal.
    """
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    conn = get_db_connection()
    cur = conn.cursor()

    # --- CONSULTA SEGURA (parametrizada) ---
    query = "SELECT * FROM users WHERE username = ? AND password = ?"

    usuario = None
    erro_sql = None
    try:
        cur.execute(query, (username, password))
        usuario = cur.fetchone()
    except sqlite3.Error as e:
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

    # Mostramos a query "modelo" (com os placeholders) e os valores
    # recebidos separadamente, só para fins didáticos — para deixar claro
    # que o valor do usuário nunca entra na string do comando SQL.
    query_exibida = (
        f"{query}   -- parâmetros enviados separadamente: "
        f"username={username!r}, password={'*' * len(password) if password else ''!r}"
    )

    return render_template(
        "login.html", mensagem=mensagem, sucesso=sucesso, query_executada=query_exibida
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)
