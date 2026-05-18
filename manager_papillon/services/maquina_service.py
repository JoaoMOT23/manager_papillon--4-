from database.conexao import conectar


# ── Máquinas ─────────────────────────────────────────────────────────────────

def listar_maquinas():
    conn = conectar()
    cur = conn.cursor()
    cur.execute("SELECT id, marca, modelo, ativa FROM maquinas_cartao ORDER BY marca")
    rows = cur.fetchall()
    conn.close()
    return rows


def cadastrar_maquina(marca, modelo=""):
    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO maquinas_cartao (marca, modelo) VALUES (?, ?)",
        (marca.strip(), modelo.strip())
    )
    conn.commit()
    maquina_id = cur.lastrowid
    conn.close()
    return maquina_id


def excluir_maquina(maquina_id):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("DELETE FROM bandeiras_cartao WHERE maquina_id = ?", (maquina_id,))
    cur.execute("DELETE FROM maquinas_cartao WHERE id = ?", (maquina_id,))
    conn.commit()
    conn.close()


# ── Bandeiras ─────────────────────────────────────────────────────────────────

BANDEIRAS_PADRAO = [
    ("Visa", "Crédito"),
    ("Visa", "Débito"),
    ("Mastercard", "Crédito"),
    ("Mastercard", "Débito"),
    ("Elo", "Crédito"),
    ("Elo", "Débito"),
    ("American Express", "Crédito"),
    ("Hipercard", "Crédito"),
    ("Pix", "Pix"),
]


def listar_bandeiras(maquina_id):
    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, bandeira, tipo FROM bandeiras_cartao WHERE maquina_id = ? ORDER BY bandeira, tipo",
        (maquina_id,)
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def adicionar_bandeira(maquina_id, bandeira, tipo):
    conn = conectar()
    cur = conn.cursor()
    # Evita duplicata
    cur.execute(
        "SELECT id FROM bandeiras_cartao WHERE maquina_id=? AND bandeira=? AND tipo=?",
        (maquina_id, bandeira, tipo)
    )
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO bandeiras_cartao (maquina_id, bandeira, tipo) VALUES (?, ?, ?)",
            (maquina_id, bandeira, tipo)
        )
        conn.commit()
    conn.close()


def excluir_bandeira(bandeira_id):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("DELETE FROM bandeiras_cartao WHERE id = ?", (bandeira_id,))
    conn.commit()
    conn.close()
