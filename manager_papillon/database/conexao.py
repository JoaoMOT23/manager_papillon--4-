import os
import sqlite3

# Sempre aponta para a pasta onde este arquivo está (database/),
# sobe um nível e usa manager.db na raiz do projeto.
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH   = os.path.join(_BASE_DIR, "manager.db")


def conectar():
    return sqlite3.connect(DB_PATH)


def adicionar_coluna(cursor, tabela, coluna, tipo):
    try:
        cursor.execute(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {tipo}")
    except sqlite3.OperationalError:
        pass


def criar_tabelas():
    conexao = conectar()
    cursor  = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            cpf_cnpj  TEXT UNIQUE NOT NULL,
            nome      TEXT NOT NULL,
            telefone  TEXT,
            endereco  TEXT,
            numero    TEXT,
            bairro    TEXT,
            cidade    TEXT,
            referencia TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_interno   TEXT UNIQUE NOT NULL,
            referencia       TEXT,
            descricao        TEXT NOT NULL,
            tipo             TEXT NOT NULL,
            unidade          TEXT NOT NULL,
            preco_unitario   REAL NOT NULL,
            largura_moldura  REAL DEFAULT 0,
            estoque_total    REAL DEFAULT 0,
            caixas           TEXT,
            status           TEXT DEFAULT 'Ativo'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ordens_servico (
            id INTEGER PRIMARY KEY AUTOINCREMENT
        )
    """)

    colunas_os = [
        ("numero_os",         "TEXT"),
        ("cliente_id",        "INTEGER"),
        ("cpf_cnpj",          "TEXT"),
        ("cliente_nome",      "TEXT"),
        ("telefone",          "TEXT"),
        ("largura",           "REAL"),
        ("altura",            "REAL"),
        ("quantidade_quadros","REAL"),
        ("data_pedido",       "TEXT"),
        ("data_entrega",      "TEXT"),
        ("dia_entrega",       "TEXT"),
        ("endereco_resumo",   "TEXT"),
        ("observacoes",       "TEXT"),
        ("status",            "TEXT DEFAULT 'Aberta'"),
        ("subtotal",          "REAL DEFAULT 0"),
        ("total",             "REAL DEFAULT 0"),
    ]
    for coluna, tipo in colunas_os:
        adicionar_coluna(cursor, "ordens_servico", coluna, tipo)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ordem_servico_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT
        )
    """)

    colunas_itens = [
        ("os_id",         "INTEGER"),
        ("produto_id",    "INTEGER"),
        ("codigo",        "TEXT"),
        ("descricao",     "TEXT"),
        ("unidade",       "TEXT"),
        ("quantidade",    "REAL"),
        ("valor_unitario","REAL"),
        ("total",         "REAL"),
    ]
    for coluna, tipo in colunas_itens:
        adicionar_coluna(cursor, "ordem_servico_itens", coluna, tipo)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS caixa (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora      TEXT DEFAULT (datetime('now','localtime')),
            descricao      TEXT NOT NULL,
            valor          REAL NOT NULL,
            tipo_pagamento TEXT NOT NULL,
            tipo_operacao  TEXT NOT NULL,
            os_id          INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS maquinas_cartao (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            marca  TEXT NOT NULL,
            modelo TEXT,
            ativa  INTEGER DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bandeiras_cartao (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            maquina_id INTEGER NOT NULL,
            bandeira   TEXT NOT NULL,
            tipo       TEXT NOT NULL
        )
    """)

    conexao.commit()
    conexao.close()
