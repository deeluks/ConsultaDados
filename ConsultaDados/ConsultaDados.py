import tkinter as tk
from tkinter import messagebox, ttk
import pyodbc

# 🔌 conexão
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=.\\SQLEXPRESS;"
    "DATABASE=sistema_pessoas;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()

# ================= LOGIN =================
def fazer_login():
    usuario = entry_usuario.get()
    senha = entry_senha.get()

    cursor.execute(
        "SELECT * FROM usuarios WHERE usuario = ? AND senha = ?",
        (usuario, senha)
    )

    if cursor.fetchone():
        messagebox.showinfo("Sucesso", "Login OK")
        janela.destroy()
        abrir_menu()
    else:
        messagebox.showerror("Erro", "Login inválido")

# ================= CADASTRO =================
def abrir_cadastro():
    cadastro = tk.Toplevel()
    cadastro.title("Cadastrar Pessoa")
    cadastro.geometry("300x250")

    tk.Label(cadastro, text="Nome").pack()
    entry_nome = tk.Entry(cadastro)
    entry_nome.pack()

    tk.Label(cadastro, text="Idade").pack()
    entry_idade = tk.Entry(cadastro)
    entry_idade.pack()

    tk.Label(cadastro, text="Gênero").pack()
    genero_var = tk.StringVar(value="H")

    tk.Radiobutton(cadastro, text="Homem", variable=genero_var, value="H").pack()
    tk.Radiobutton(cadastro, text="Mulher", variable=genero_var, value="M").pack()

    def salvar():
        cursor.execute(
            "INSERT INTO pessoas (nome, idade, genero) VALUES (?, ?, ?)",
            (entry_nome.get(), entry_idade.get(), genero_var.get())
        )
        conn.commit()
        messagebox.showinfo("Sucesso", "Pessoa cadastrada!")
        cadastro.destroy()

    tk.Button(cadastro, text="Salvar", command=salvar).pack(pady=10)

# ================= CONSULTA =================
def abrir_consulta():
    consulta = tk.Toplevel()
    consulta.title("Consultar Pessoas")
    consulta.geometry("600x350")

    style = ttk.Style()
    style.configure("Treeview", rowheight=25)
    style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

    tabela = ttk.Treeview(
        consulta,
        columns=("ID", "Nome", "Idade", "Genero"),
        show="headings"
    )

    # cabeçalhos
    tabela.heading("ID", text="ID")
    tabela.heading("Nome", text="Nome")
    tabela.heading("Idade", text="Idade")
    tabela.heading("Genero", text="Gênero")

    # centralizar colunas
    tabela.column("ID", anchor="center", width=50)
    tabela.column("Nome", anchor="center", width=200)
    tabela.column("Idade", anchor="center", width=80)
    tabela.column("Genero", anchor="center", width=80)

    tabela.pack(fill="both", expand=True, pady=10)

    # zebra (linhas alternadas)
    tabela.tag_configure("par", background="#f2f2f2")
    tabela.tag_configure("impar", background="white")

    def carregar():
        for item in tabela.get_children():
            tabela.delete(item)

        cursor.execute("SELECT * FROM pessoas")
        for i, pessoa in enumerate(cursor.fetchall()):
            tag = "par" if i % 2 == 0 else "impar"
            tabela.insert("", "end",
                          values=(pessoa.id, pessoa.nome, pessoa.idade, pessoa.genero),
                          tags=(tag,))

    # ================= EXCLUIR =================
    def excluir():
        selecionado = tabela.selection()
        if not selecionado:
            messagebox.showerror("Erro", "Selecione alguém")
            return

        id_pessoa = tabela.item(selecionado)["values"][0]

        cursor.execute("DELETE FROM pessoas WHERE id = ?", (id_pessoa,))
        conn.commit()
        carregar()

    # ================= EDITAR =================
    def editar():
        selecionado = tabela.selection()
        if not selecionado:
            messagebox.showerror("Erro", "Selecione alguém")
            return

        dados = tabela.item(selecionado)["values"]
        id_pessoa, nome, idade, genero = dados

        editar_janela = tk.Toplevel()
        editar_janela.title("Editar Pessoa")
        editar_janela.geometry("300x250")

        tk.Label(editar_janela, text="Nome").pack()
        entry_nome = tk.Entry(editar_janela)
        entry_nome.insert(0, nome)
        entry_nome.pack()

        tk.Label(editar_janela, text="Idade").pack()
        entry_idade = tk.Entry(editar_janela)
        entry_idade.insert(0, idade)
        entry_idade.pack()

        genero_var = tk.StringVar(value=genero)

        tk.Radiobutton(editar_janela, text="Homem", variable=genero_var, value="H").pack()
        tk.Radiobutton(editar_janela, text="Mulher", variable=genero_var, value="M").pack()

        def salvar_edicao():
            cursor.execute(
                "UPDATE pessoas SET nome=?, idade=?, genero=? WHERE id=?",
                (entry_nome.get(), entry_idade.get(), genero_var.get(), id_pessoa)
            )
            conn.commit()

            messagebox.showinfo("Sucesso", "Atualizado!")
            editar_janela.destroy()
            carregar()

        tk.Button(editar_janela, text="Salvar", command=salvar_edicao).pack(pady=10)

    # botões
    frame = tk.Frame(consulta)
    frame.pack(pady=5)

    tk.Button(frame, text="Atualizar", command=carregar).grid(row=0, column=0, padx=5)
    tk.Button(frame, text="Editar", command=editar).grid(row=0, column=1, padx=5)
    tk.Button(frame, text="Excluir", command=excluir).grid(row=0, column=2, padx=5)

    carregar()

# ================= MENU =================
def abrir_menu():
    menu = tk.Tk()
    menu.title("Menu")
    menu.geometry("300x250")

    tk.Label(menu, text="Sistema", font=("Arial", 14)).pack(pady=10)

    tk.Button(menu, text="Cadastrar", width=20, command=abrir_cadastro).pack(pady=5)
    tk.Button(menu, text="Consultar", width=20, command=abrir_consulta).pack(pady=5)
    tk.Button(menu, text="Sair", width=20, command=menu.destroy).pack(pady=20)

    menu.mainloop()

# ================= LOGIN UI =================
janela = tk.Tk()
janela.title("Login")
janela.geometry("300x200")

tk.Label(janela, text="Usuário").pack(pady=5)
entry_usuario = tk.Entry(janela)
entry_usuario.pack()

tk.Label(janela, text="Senha").pack(pady=5)
entry_senha = tk.Entry(janela, show="*")
entry_senha.pack()

tk.Button(janela, text="Entrar", command=fazer_login).pack(pady=10)

janela.mainloop()