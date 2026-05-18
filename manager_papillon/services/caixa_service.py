from database.conexao import conectar


def registrar_transacao(descricao, valor, tipo_pagamento, tipo_operacao, os_id=None):
    """
    tipo_pagamento: 'Dinheiro', 'Cartao', 'Pix'
    tipo_operacao:  'Entrada', 'Saida'
    """
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO caixa (
            descricao,
            valor,
            tipo_pagamento,
            tipo_operacao,
            os_id
        )
        VALUES (?, ?, ?, ?, ?)
    """, (descricao, valor, tipo_pagamento, tipo_operacao, os_id))

    conexao.commit()
    conexao.close()


def listar_transacoes(data_inicio=None, data_fim=None):
    conexao = conectar()
    cursor = conexao.cursor()

    if data_inicio and data_fim:
        cursor.execute("""
            SELECT
                id,
                data_hora,
                descricao,
                valor,
                tipo_pagamento,
                tipo_operacao,
                os_id
            FROM caixa
            WHERE DATE(data_hora) BETWEEN ? AND ?
            ORDER BY id DESC
        """, (data_inicio, data_fim))
    else:
        cursor.execute("""
            SELECT
                id,
                data_hora,
                descricao,
                valor,
                tipo_pagamento,
                tipo_operacao,
                os_id
            FROM caixa
            ORDER BY id DESC
        """)

    transacoes = cursor.fetchall()
    conexao.close()

    return transacoes


def resumo_caixa(data_inicio=None, data_fim=None):
    conexao = conectar()
    cursor = conexao.cursor()

    if data_inicio and data_fim:
        filtro = "WHERE DATE(data_hora) BETWEEN ? AND ?"
        params = (data_inicio, data_fim)
    else:
        filtro = ""
        params = ()

    cursor.execute(f"""
        SELECT
            COALESCE(SUM(CASE WHEN tipo_operacao = 'Entrada' AND tipo_pagamento = 'Dinheiro' THEN valor ELSE 0 END), 0),
            COALESCE(SUM(CASE WHEN tipo_operacao = 'Entrada' AND tipo_pagamento = 'Cartao'  THEN valor ELSE 0 END), 0),
            COALESCE(SUM(CASE WHEN tipo_operacao = 'Entrada' AND tipo_pagamento = 'Pix'     THEN valor ELSE 0 END), 0),
            COALESCE(SUM(CASE WHEN tipo_operacao = 'Saida'                                  THEN valor ELSE 0 END), 0),
            COALESCE(SUM(CASE WHEN tipo_operacao = 'Entrada'                                THEN valor ELSE 0 END), 0)
        FROM caixa
        {filtro}
    """, params)

    row = cursor.fetchone()
    conexao.close()

    return {
        "dinheiro":   row[0],
        "cartao":     row[1],
        "pix":        row[2],
        "total_saida": row[3],
        "total_entrada": row[4],
        "saldo": row[4] - row[3],
    }


def excluir_transacao(transacao_id):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM caixa WHERE id = ?", (transacao_id,))
    conexao.commit()
    conexao.close()
