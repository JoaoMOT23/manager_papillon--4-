from database.conexao import conectar


def gerar_numero_os():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT MAX(id) FROM ordens_servico")
    ultimo_id = cursor.fetchone()[0]

    conexao.close()

    proximo = 1 if ultimo_id is None else ultimo_id + 1
    return str(proximo).zfill(6)


def salvar_os(os_dados, itens):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO ordens_servico (
            numero_os,
            cliente_id,
            cpf_cnpj,
            cliente_nome,
            telefone,
            largura,
            altura,
            quantidade_quadros,
            data_pedido,
            data_entrega,
            dia_entrega,
            endereco_resumo,
            observacoes,
            status,
            subtotal,
            total
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        os_dados["numero_os"],
        os_dados["cliente_id"],
        os_dados["cpf_cnpj"],
        os_dados["cliente_nome"],
        os_dados["telefone"],
        os_dados["largura"],
        os_dados["altura"],
        os_dados["quantidade_quadros"],
        os_dados["data_pedido"],
        os_dados["data_entrega"],
        os_dados["dia_entrega"],
        os_dados["endereco_resumo"],
        os_dados["observacoes"],
        os_dados["status"],
        os_dados["subtotal"],
        os_dados["total"]
    ))

    os_id = cursor.lastrowid

    for item in itens:
        cursor.execute("""
            INSERT INTO ordem_servico_itens (
                os_id,
                produto_id,
                codigo,
                descricao,
                unidade,
                quantidade,
                valor_unitario,
                total
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            os_id,
            item.get("produto_id"),
            item["codigo"],
            item["descricao"],
            item["unidade"],
            item["quantidade"],
            item["valor_unitario"],
            item["total"]
        ))

    conexao.commit()
    conexao.close()

    return os_id


def listar_os():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            numero_os,
            cliente_nome,
            telefone,
            largura,
            altura,
            quantidade_quadros,
            data_pedido,
            data_entrega,
            dia_entrega,
            status,
            total,
            observacoes
        FROM ordens_servico
        ORDER BY id DESC
    """)

    ordens = cursor.fetchall()
    conexao.close()

    return ordens


def listar_os_por_data_entrega(data_entrega):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            numero_os,
            cliente_nome,
            telefone,
            largura,
            altura,
            quantidade_quadros,
            data_pedido,
            data_entrega,
            dia_entrega,
            status,
            total,
            observacoes
        FROM ordens_servico
        WHERE data_entrega = ?
        ORDER BY id DESC
    """, (data_entrega,))

    ordens = cursor.fetchall()
    conexao.close()

    return ordens


def resumo_por_dia_entrega():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            dia_entrega,
            data_entrega,
            COUNT(*) as quantidade
        FROM ordens_servico
        WHERE status != 'Entregue'
          AND status != 'Cancelada'
        GROUP BY dia_entrega, data_entrega
        ORDER BY data_entrega
    """)

    resumo = cursor.fetchall()
    conexao.close()

    return resumo


def contar_os_abertas():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM ordens_servico
        WHERE status = 'Aberta'
    """)

    total = cursor.fetchone()[0]
    conexao.close()

    return total


def contar_os_prontas():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM ordens_servico
        WHERE status = 'Pronta'
    """)

    total = cursor.fetchone()[0]
    conexao.close()

    return total