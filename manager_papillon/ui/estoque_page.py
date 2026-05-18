from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLineEdit,
    QPushButton,
    QFrame,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QScrollArea
)

from services.produto_service import (
    salvar_produto,
    listar_produtos,
    gerar_codigo_interno,
    editar_produto,
    excluir_produto
)


class EstoquePage(QWidget):

    def __init__(self):
        super().__init__()

        self.produto_id_edicao = None

        outer_layout = QVBoxLayout()
        outer_layout.setContentsMargins(10, 10, 10, 10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()

        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)

        # ==================================================
        # TÍTULO
        # ==================================================

        titulo = QLabel("Produtos / Estoque")
        titulo.setObjectName("titulo_pagina")

        main_layout.addWidget(titulo)

        # ==================================================
        # CARD
        # ==================================================

        card = QFrame()

        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(15)

        # ==================================================
        # FORMULÁRIO
        # ==================================================

        form_layout = QGridLayout()
        form_layout.setHorizontalSpacing(15)
        form_layout.setVerticalSpacing(10)

        self.input_codigo = QLineEdit()
        self.input_codigo.setReadOnly(True)

        self.input_referencia = QLineEdit()
        self.input_descricao = QLineEdit()

        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems([
            "Moldura",
            "Vidro",
            "Fundo",
            "Ferragem",
            "Serviço",
            "Outros"
        ])

        self.combo_unidade = QComboBox()
        self.combo_unidade.addItems([
            "UN",
            "ML",
            "M²"
        ])

        self.input_preco = QLineEdit()
        self.input_largura = QLineEdit()
        self.input_caixas = QLineEdit()
        self.input_estoque = QLineEdit()

        self.combo_status = QComboBox()
        self.combo_status.addItems([
            "Ativo",
            "Inativo"
        ])

        campos = [
            self.input_codigo,
            self.input_referencia,
            self.input_descricao,
            self.input_preco,
            self.input_largura,
            self.input_caixas,
            self.input_estoque
        ]

        for campo in campos:
            campo.setMinimumHeight(36)

        self.combo_tipo.setMinimumHeight(36)
        self.combo_unidade.setMinimumHeight(36)
        self.combo_status.setMinimumHeight(36)

        form_layout.addWidget(QLabel("Código interno"), 0, 0)
        form_layout.addWidget(QLabel("Referência comercial"), 0, 1)
        form_layout.addWidget(QLabel("Descrição"), 0, 2)

        form_layout.addWidget(self.input_codigo, 1, 0)
        form_layout.addWidget(self.input_referencia, 1, 1)
        form_layout.addWidget(self.input_descricao, 1, 2)

        form_layout.addWidget(QLabel("Tipo"), 2, 0)
        form_layout.addWidget(QLabel("Unidade"), 2, 1)
        form_layout.addWidget(QLabel("Preço"), 2, 2)

        form_layout.addWidget(self.combo_tipo, 3, 0)
        form_layout.addWidget(self.combo_unidade, 3, 1)
        form_layout.addWidget(self.input_preco, 3, 2)

        form_layout.addWidget(QLabel("Largura moldura (cm)"), 4, 0)
        form_layout.addWidget(QLabel("Caixas"), 4, 1)
        form_layout.addWidget(QLabel("Estoque"), 4, 2)

        form_layout.addWidget(self.input_largura, 5, 0)
        form_layout.addWidget(self.input_caixas, 5, 1)
        form_layout.addWidget(self.input_estoque, 5, 2)

        form_layout.addWidget(QLabel("Status"), 6, 0)
        form_layout.addWidget(self.combo_status, 7, 0)

        card_layout.addLayout(form_layout)

        # ==================================================
        # BOTÕES
        # ==================================================

        botoes_layout = QHBoxLayout()
        botoes_layout.addStretch()

        btn_novo = QPushButton("Novo")
        btn_limpar = QPushButton("Limpar")
        btn_salvar = QPushButton("+ Salvar")
        btn_editar = QPushButton("Editar")
        btn_excluir = QPushButton("Excluir")

        botoes = [
            btn_novo,
            btn_limpar,
            btn_salvar,
            btn_editar,
            btn_excluir
        ]

        for botao in botoes:
            botao.setMinimumHeight(40)

        btn_novo.clicked.connect(self.novo_produto)
        btn_limpar.clicked.connect(self.limpar_campos)
        btn_salvar.clicked.connect(self.salvar)
        btn_editar.clicked.connect(self.carregar_produto)
        btn_excluir.clicked.connect(self.excluir)

        botoes_layout.addWidget(btn_novo)
        botoes_layout.addWidget(btn_limpar)
        botoes_layout.addWidget(btn_salvar)
        botoes_layout.addWidget(btn_editar)
        botoes_layout.addWidget(btn_excluir)

        card_layout.addLayout(botoes_layout)

        card.setLayout(card_layout)

        main_layout.addWidget(card)

        # ==================================================
        # TABELA
        # ==================================================

        self.tabela = QTableWidget()

        self.tabela.setColumnCount(10)

        self.tabela.setHorizontalHeaderLabels([
            "Cód. interno",
            "Referência",
            "Descrição",
            "Tipo",
            "Un",
            "Preço",
            "Largura",
            "Caixas",
            "Estoque",
            "Status"
        ])

        self.tabela.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.tabela.setMinimumHeight(300)

        main_layout.addWidget(self.tabela)

        content.setLayout(main_layout)

        scroll.setWidget(content)

        outer_layout.addWidget(scroll)

        self.setLayout(outer_layout)

        self.novo_produto()
        self.carregar_tabela()

    # ==================================================
    # NOVO
    # ==================================================

    def novo_produto(self):

        self.produto_id_edicao = None

        self.input_codigo.setText(
            gerar_codigo_interno()
        )

    # ==================================================
    # LIMPAR
    # ==================================================

    def limpar_campos(self):

        self.input_referencia.clear()
        self.input_descricao.clear()
        self.input_preco.clear()
        self.input_largura.clear()
        self.input_caixas.clear()
        self.input_estoque.clear()

        self.combo_tipo.setCurrentIndex(0)
        self.combo_unidade.setCurrentIndex(0)
        self.combo_status.setCurrentIndex(0)

        self.novo_produto()

    # ==================================================
    # SALVAR
    # ==================================================

    def salvar(self):

        produto = {
            "codigo_interno": self.input_codigo.text(),
            "referencia": self.input_referencia.text().strip().upper(),
            "descricao": self.input_descricao.text().strip().upper(),
            "tipo": self.combo_tipo.currentText(),
            "unidade": self.combo_unidade.currentText(),
            "preco_unitario": self.input_preco.text(),
            "largura_moldura": self.input_largura.text(),
            "estoque_total": self.input_estoque.text(),
            "caixas": self.input_caixas.text().strip().upper(),
            "status": self.combo_status.currentText()
        }

        if produto["referencia"] == "":
            QMessageBox.warning(
                self,
                "Erro",
                "Informe a referência."
            )
            return

        if self.produto_id_edicao is None:

            salvar_produto(produto)

            QMessageBox.information(
                self,
                "Sucesso",
                "Produto salvo."
            )

        else:

            editar_produto(
                self.produto_id_edicao,
                produto
            )

            QMessageBox.information(
                self,
                "Sucesso",
                "Produto atualizado."
            )

        self.carregar_tabela()
        self.limpar_campos()

    # ==================================================
    # TABELA
    # ==================================================

    def carregar_tabela(self):

        produtos = listar_produtos()

        self.tabela.setRowCount(0)

        for produto in produtos:

            linha = self.tabela.rowCount()

            self.tabela.insertRow(linha)

            for coluna in range(10):

                valor = produto[coluna + 1]

                item = QTableWidgetItem(str(valor))

                self.tabela.setItem(
                    linha,
                    coluna,
                    item
                )

    # ==================================================
    # EDITAR
    # ==================================================

    def carregar_produto(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            return

        produtos = listar_produtos()

        produto = produtos[linha]

        self.produto_id_edicao = produto[0]

        self.input_codigo.setText(str(produto[1]))
        self.input_referencia.setText(str(produto[2]))
        self.input_descricao.setText(str(produto[3]))

        self.combo_tipo.setCurrentText(str(produto[4]))
        self.combo_unidade.setCurrentText(str(produto[5]))

        self.input_preco.setText(str(produto[6]))
        self.input_largura.setText(str(produto[7]))
        self.input_estoque.setText(str(produto[8]))
        self.input_caixas.setText(str(produto[9]))

        self.combo_status.setCurrentText(str(produto[10]))

    # ==================================================
    # EXCLUIR
    # ==================================================

    def excluir(self):

        linha = self.tabela.currentRow()

        if linha < 0:
            return

        produtos = listar_produtos()

        produto = produtos[linha]

        confirmar = QMessageBox.question(
            self,
            "Excluir",
            "Deseja excluir este produto?"
        )

        if confirmar == QMessageBox.Yes:

            excluir_produto(produto[0])

            QMessageBox.information(
                self,
                "Sucesso",
                "Produto excluído."
            )

            self.carregar_tabela()
            self.limpar_campos()