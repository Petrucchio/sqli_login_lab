"""
db.py — cria e popula o banco SQLite usado pelo laboratório de login.

Execute este script uma vez antes de iniciar o app.py:
    python db.py
"""

import sqlite3

DB_NAME = "lab.db"


def create_and_seed_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS users")

    cur.execute(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        """
    )

    usuarios = [
        # Usuário-alvo do laboratório (a senha aqui é só didática — em uma
        # aplicação real, senha JAMAIS deve ficar em texto plano no banco,
        # o correto é armazenar apenas o hash, ex: com bcrypt/argon2).
        ("administrator", "K7$mQ2!vXpL9zR4w"),
        ("carlos",        "monteroroja123"),
        ("wiener",        "peterwiener2024"),
    ]

    cur.executemany(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        usuarios,
    )

    conn.commit()
    conn.close()
    print(f"Banco '{DB_NAME}' criado e populado com {len(usuarios)} usuários.")


if __name__ == "__main__":
    create_and_seed_db()
