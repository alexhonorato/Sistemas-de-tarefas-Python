from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "segredo123"

# ---------- Função auxiliar ----------
def get_db():
    conn = sqlite3.connect("banco.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------- Rotas ----------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']

        if not nome or not email or not senha:
            flash("⚠️ Preencha todos os campos!", "warning")
            return redirect(url_for('cadastro'))

        senha_hash = generate_password_hash(senha)

        conn = get_db()
        try:
            conn.execute("INSERT INTO usuario (nome, email, senha) VALUES (?, ?, ?)", (nome, email, senha_hash))
            conn.commit()
            flash("✅ Conta criada com sucesso! Faça login.", "success")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("❌ Este e-mail já está cadastrado.", "danger")
        finally:
            conn.close()
    return render_template('cadastro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']

        conn = get_db()
        user = conn.execute("SELECT * FROM usuario WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user['senha'], senha):
            session['user_id'] = user['id']
            session['nome'] = user['nome']
            flash(f"👋 Bem-vindo(a), {user['nome']}!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("❌ Email ou senha incorretos.", "danger")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash("⚠️ Faça login para acessar o painel.", "warning")
        return redirect(url_for('login'))

    conn = get_db()
    tarefas = conn.execute("SELECT * FROM tarefa WHERE usuario_id = ?", (session['user_id'],)).fetchall()
    conn.close()
    return render_template('dashboard.html', nome=session['nome'], tarefas=tarefas)

@app.route('/add', methods=['POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    titulo = request.form['titulo']
    descricao = request.form['descricao']

    if not titulo:
        flash("⚠️ O título é obrigatório.", "warning")
        return redirect(url_for('dashboard'))

    conn = get_db()
    conn.execute("INSERT INTO tarefa (usuario_id, titulo, descricao) VALUES (?, ?, ?)",
                 (session['user_id'], titulo, descricao))
    conn.commit()
    conn.close()
    flash("✅ Tarefa adicionada com sucesso!", "success")
    return redirect(url_for('dashboard'))

@app.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()
    conn.execute("DELETE FROM tarefa WHERE id = ? AND usuario_id = ?", (id, session['user_id']))
    conn.commit()
    conn.close()
    flash("🗑️ Tarefa excluída!", "info")
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    flash("👋 Logout realizado com sucesso.", "success")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)

