import sqlite3
import matplotlib.pyplot as plt
from datetime import datetime

conexao = sqlite3.connect("banco.db")
cursor = conexao.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS contas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT UNIQUE,
    senha TEXT,
    saldo REAL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS movimentacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conta_id INTEGER,
    tipo TEXT,
    valor REAL,
    saldo_atual REAL,
    data TEXT,
    FOREIGN KEY (conta_id) REFERENCES contas(id)
)
""")
conexao.commit()

def criar_conta():
    nome = input("Nome do usuário: ")
    senha = input("Senha: ")

    try:
        cursor.execute(
            "INSERT INTO contas (nome, senha, saldo) VALUES (?, ?, ?)",
            (nome, senha, 0)
        )
        conexao.commit()
        print("\nConta criada com sucesso!")
    except sqlite3.IntegrityError:
        print("\nUsuário já existe!")

def login():
    nome = input("Usuário: ")
    senha = input("Senha: ")

    cursor.execute(
        "SELECT id FROM contas WHERE nome = ? AND senha = ?",
        (nome, senha)
    )
    return cursor.fetchone()

def registrar_movimentacao(id_conta, tipo, valor, saldo):
    cursor.execute("""
        INSERT INTO movimentacoes
        (conta_id, tipo, valor, saldo_atual, data)
        VALUES (?, ?, ?, ?, ?)
    """, (
        id_conta,
        tipo,
        valor,
        saldo,
        datetime.now().strftime("%d/%m/%Y %H:%M")
    ))

def grafico_financeiro(id_conta):
    cursor.execute("""
        SELECT tipo, valor, data 
        FROM movimentacoes 
        WHERE conta_id = ?
    """, (id_conta,))
    
    dados = cursor.fetchall()

    if not dados:
        print("Nenhuma movimentação registrada.")
        return

    valores = []
    cores = []
    labels = []

    for tipo, valor, data in dados:
        if tipo == "Depósito":
            valores.append(valor)
            cores.append("green")
        else:
            valores.append(-valor)
            cores.append("red")
        labels.append(data)

    plt.figure(figsize=(10, 5))
    plt.bar(labels, valores, color=cores)
    plt.axhline(0)
    plt.xlabel("Data")
    plt.ylabel("Valor (R$)")
    plt.title("Movimentações Financeiras da Conta")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def menu_conta(id_conta):
    while True:
        cursor.execute("SELECT saldo FROM contas WHERE id = ?", (id_conta,))
        saldo = cursor.fetchone()[0]

        print("\nMENU")
        print("1 - Ver Saldo")
        print("2 - Depositar")
        print("3 - Sacar")
        print("4 - Gráfico Financeiro")
        print("5 - Sair")

        opcao = input("Escolha: ")

        if opcao == "1":
            print(f"\nSeu saldo é: R$ {saldo:.2f}")

        elif opcao == "2":
            try:
                deposito = float(input("Valor do depósito: "))
                if deposito <= 0:
                    print("Valor inválido!")
                else:
                    saldo += deposito
                    cursor.execute(
                        "UPDATE contas SET saldo = ? WHERE id = ?",
                        (saldo, id_conta)
                    )
                    registrar_movimentacao(id_conta, "Depósito", deposito, saldo)
                    conexao.commit()
                    print("Depósito realizado com sucesso!")
            except ValueError:
                print("Valor inválido!")

        elif opcao == "3":
            try:
                saque = float(input("Valor do saque: "))
                if saque > saldo:
                    print("Saldo insuficiente!")
                elif saque <= 0:
                    print("Valor inválido!")
                else:
                    saldo -= saque
                    cursor.execute(
                        "UPDATE contas SET saldo = ? WHERE id = ?",
                        (saldo, id_conta)
                    )
                    registrar_movimentacao(id_conta, "Saque", saque, saldo)
                    conexao.commit()
                    print("Saque realizado com sucesso!")
            except ValueError:
                print("Valor inválido!")

        elif opcao == "4":
            grafico_financeiro(id_conta)

        elif opcao == "5":
            print("Saindo da conta...")
            break

        else:
            print("Opção inválida!")

while True:
    print("\nBANCO PYTHON")
    print("1 - Criar conta")
    print("2 - Login")
    print("3 - Sair")

    opcao = input("Escolha: ")

    if opcao == "1":
        criar_conta()

    elif opcao == "2":
        conta = login()
        if conta:
            print("\nLogin realizado com sucesso!")
            menu_conta(conta[0])
        else:
            print("\nUsuário ou senha incorretos!")

    elif opcao == "3":
        print("Até logo!")
        break

    else:
        print("Opção inválida!")

# Fecha conexão ao sair
conexao.close()