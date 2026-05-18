from database.conexao import conectar


def converter_float(valor):
    try:
        return float(str(valor).replace(",", "."))
    except:
        return 0.0


def gerar_codigo_interno():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT MAX(id) FROM produtos")
    resultado = cursor.fetchone()[0]

    conexao.close()

    proximo = 1 if resultado is None else resultado + 1

    return str(proximo).zfill(6)


def salvar_produto(produto):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO produtos (
            codigo_interno,
            referencia,
            descricao,
            tipo,
            unidade,
            preco_unitario,
            largura_moldura,
            estoque_total,
            caixas,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        produto["codigo_interno"],
        produto["referencia"],
        produto["descricao"],
        produto["tipo"],
        produto["unidade"],
        converter_float(produto["preco_unitario"]),
        converter_float(produto["largura_moldura"]),
        converter_float(produto["estoque_total"]),
        produto["caixas"],
        produto["status"]
    ))

    conexao.commit()
    conexao.close()


def listar_produtos():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            codigo_interno,
            referencia,
            descricao,
            tipo,
            unidade,
            preco_unitario,
            largura_moldura,
            estoque_total,
            caixas,
            status
        FROM produtos
        ORDER BY id DESC
    """)

    produtos = cursor.fetchall()

    conexao.close()

    return produtos


def buscar_produtos_por_termo(termo):
    conexao = conectar()
    cursor = conexao.cursor()

    termo = termo.strip().upper()

    cursor.execute("""
        SELECT
            id,
            codigo_interno,
            referencia,
            descricao,
            tipo,
            unidade,
            preco_unitario,
            largura_moldura,
            estoque_total,
            caixas,
            status
        FROM produtos
        WHERE UPPER(codigo_interno) LIKE ?
           OR UPPER(referencia) LIKE ?
           OR UPPER(descricao) LIKE ?
        ORDER BY referencia
    """, (
        f"%{termo}%",
        f"%{termo}%",
        f"%{termo}%"
    ))

    produtos = cursor.fetchall()

    conexao.close()

    return produtos


def editar_produto(produto_id, produto):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE produtos
        SET referencia = ?,
            descricao = ?,
            tipo = ?,
            unidade = ?,
            preco_unitario = ?,
            largura_moldura = ?,
            estoque_total = ?,
            caixas = ?,
            status = ?
        WHERE id = ?
    """, (
        produto["referencia"],
        produto["descricao"],
        produto["tipo"],
        produto["unidade"],
        converter_float(produto["preco_unitario"]),
        converter_float(produto["largura_moldura"]),
        converter_float(produto["estoque_total"]),
        produto["caixas"],
        produto["status"],
        produto_id
    ))

    conexao.commit()
    conexao.close()


def excluir_produto(produto_id):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        "DELETE FROM produtos WHERE id = ?",
        (produto_id,)
    )

    conexao.commit()
    conexao.close()