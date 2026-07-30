# Laboratório didático: SQL Injection em formulário de login

Réplica simplificada do laboratório da PortSwigger *"SQL injection
vulnerability allowing login bypass"*, feita com Flask + SQLite, para
estudo local.

⚠️ **Uso exclusivo para aprendizado em ambiente controlado.** O código
concatena strings diretamente na query SQL de propósito, e armazena senha
em texto plano — não use esse padrão em aplicações reais.

## Estrutura

```
sqli_login_lab/
├── app.py               # aplicação Flask com a rota vulnerável /login
├── db.py                # cria e popula o banco lab.db
└── templates/
    └── login.html        # formulário de login
```

## Como executar

1. Crie e ative um ambiente virtual:
   ```bash
   python -m venv venv
   ```
   - **Linux/macOS:** `source venv/bin/activate`
   - **Windows PowerShell:** `venv\Scripts\Activate.ps1`
   - **Windows cmd:** `venv\Scripts\activate.bat`

2. Instale o Flask:
   ```bash
   pip install flask
   ```

3. Crie e popule o banco de dados:
   ```bash
   python db.py
   ```

4. Inicie o servidor:
   ```bash
   python app.py
   ```

5. Acesse `http://127.0.0.1:5000/` no navegador.

## Usuários cadastrados (via db.py)

| username        | password            |
|------------------|----------------------|
| administrator     | K7$mQ2!vXpL9zR4w     |
| carlos            | monteroroja123        |
| wiener            | peterwiener2024        |

## Testando a vulnerabilidade

A consulta executada em `/login` é montada assim:

```python
query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
```

**Payload de bypass de autenticação** — no campo "Usuário", digite:

```
administrator'--
```

Deixe o campo "Senha" com qualquer valor (ou em branco) e envie. O `--`
comenta o restante da query, eliminando a checagem `AND password = '...'`
— o login é aceito mesmo sem saber a senha real.

Outra variação equivalente:

```
administrator' --
```
(alguns bancos exigem espaço após o `--` para o comentário funcionar;
o SQLite aceita ambas as formas)

A página exibe, para fins didáticos, a consulta SQL exatamente como foi
executada, então dá pra acompanhar visualmente o efeito do payload.

## Versão corrigida (app_secure.py)

O arquivo `app_secure.py` é a mesma aplicação, mas com a vulnerabilidade
corrigida, usando **consulta parametrizada** (prepared statement) em vez de
concatenação de string:

```python
# Vulnerável (app.py) — os valores do usuário viram parte do comando SQL
query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
cur.execute(query)

# Corrigido (app_secure.py) — os valores são passados à parte, como parâmetros
query = "SELECT * FROM users WHERE username = ? AND password = ?"
cur.execute(query, (username, password))
```

Com os placeholders `?`, o driver `sqlite3` sempre trata os valores
recebidos como **dado**, nunca como parte do comando SQL — mesmo que o
usuário digite aspas, `--`, `OR '1'='1'`, etc.

### Como rodar a versão segura

```bash
python app_secure.py
```

Sobe na porta **5001** (para poder rodar ao mesmo tempo que a versão
vulnerável, que usa a porta 5000): `http://127.0.0.1:5001/`

### Comparando os dois comportamentos

| Payload em `username`          | app.py (vulnerável)                          | app_secure.py (corrigido)  |
|----------------------------------|-----------------------------------------------|-------------------------------|
| `administrator` + senha certa    | Login realizado com sucesso                   | Mesmo comportamento           |
| `administrator` + senha errada   | Credenciais inválidas                         | Mesmo comportamento           |
| `administrator'--`               | Bypassa a senha, login aceito                 | Credenciais inválidas         |
| `' OR '1'='1'--`                 | Bypassa a senha, login aceito                 | Credenciais inválidas         |

## Próximo passo sugerido

Assim como no laboratório anterior (filtro de categoria), a correção
recomendada é trocar a concatenação por uma **consulta parametrizada**:

```python
query = "SELECT * FROM users WHERE username = ? AND password = ?"
cur.execute(query, (username, password))
```

(Vale reforçar: mesmo com a query parametrizada, armazenar senha em texto
plano continua sendo uma prática ruim em uma aplicação real — o ideal é
guardar apenas um hash da senha, gerado com uma função própria para isso,
como bcrypt ou argon2. Isso foge do escopo deste laboratório, que foca
especificamente na vulnerabilidade de SQL Injection.)

## Observação sobre o conteúdo

Não verifiquei se a estrutura corresponde 100% ao laboratório oficial da
PortSwigger (posso ter tomado liberdades didáticas nos nomes de usuários e
senhas) — recomendo comparar com o laboratório real na plataforma Web
Security Academy caso o objetivo seja replicar o exercício oficial com
fidelidade total.
