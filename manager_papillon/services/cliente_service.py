from database.conexao import conectar


def salvar_cliente(cliente):

    conexao = conectar()

    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO clientes (
            cpf_cnpj,
            nome,
            telefone,
            endereco,
            numero,
            bairro,
            cidade,
            referencia
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (

        cliente["cpf_cnpj"],
        cliente["nome"],
        cliente["telefone"],
        cliente["endereco"],
        cliente["numero"],
        cliente["bairro"],
        cliente["cidade"],
        cliente["referencia"]

    ))

    conexao.commit()

    conexao.close()


def listar_clientes():

    conexao = conectar()

    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            cpf_cnpj,
            nome,
            telefone,
            endereco,
            numero,
            bairro,
            cidade,
            referencia
        FROM clientes
        ORDER BY nome
    """)

    clientes = cursor.fetchall()

    conexao.close()

    return clientes


def buscar_cliente_por_cpf(cpf_cnpj):

    conexao = conectar()

    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            cpf_cnpj,
            nome,
            telefone,
            endereco,
            numero,
            bairro,
            cidade,
            referencia
        FROM clientes
        WHERE cpf_cnpj = ?
    """, (cpf_cnpj,))

    cliente = cursor.fetchone()

    conexao.close()

    return cliente