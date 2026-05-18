from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLineEdit,
    QPushButton,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox
)

from services.cliente_service import (
    salvar_cliente,
    listar_clientes,
    buscar_cliente_por_cpf
)


class ClientesPage(QWidget):

    def __init__(self):
        super().__init__()

        self.cliente_editando_id = None

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        titulo = QLabel("Clientes")
        titulo.setObjectName("titulo_pagina")

        main_layout.addWidget(titulo)

        # ==================================================
        # CARD FORMULÁRIO
        # ==================================================

        card = QFrame()

        form_layout = QGridLayout()
        form_layout.setContentsMargins(20, 20, 20, 20)
        form_layout.setHorizontalSpacing(15)
        form_layout.setVerticalSpacing(10)

        # CAMPOS

        self.input_cpf = QLineEdit()
        self.input_nome = QLineEdit()
        self.input_telefone = QLineEdit()

        self.input_endereco = QLineEdit()
        self.input_numero = QLineEdit()
        self.input_bairro = QLineEdit()

        self.input_cidade = QLineEdit()
        self.input_referencia = QLineEdit()

        campos = [
            self.input_cpf,
            self.input_nome,
            self.input_telefone,
            self.input_endereco,
            self.input_numero,
            self.input_bairro,
            self.input_cidade,
            self.input_referencia
        ]

        for campo in campos:
            campo.setMinimumHeight(36)

        # LINHA 1

        form_layout.addWidget(QLabel("CPF/CNPJ"), 0, 0)
        form_layout.addWidget(QLabel("Nome completo"), 0, 1)
        form_layout.addWidget(QLabel("Telefone"), 0, 2)

        form_layout.addWidget(self.input_cpf, 1, 0)
        form_layout.addWidget(self.input_nome, 1, 1)
        form_layout.addWidget(self.input_telefone, 1, 2)

        # LINHA 2

        form_layout.addWidget(QLabel("Endereço"), 2, 0)
        form_layout.addWidget(QLabel("Número"), 2, 1)
        form_layout.addWidget(QLabel("Bairro"), 2, 2)

        form_layout.addWidget(self.input_endereco, 3, 0)
        form_layout.addWidget(self.input_numero, 3, 1)
        form_layout.addWidget(self.input_bairro, 3, 2)

        # LINHA 3

        form_layout.addWidget(QLabel("Cidade"), 4, 0)
        form_layout.addWidget(QLabel("Referência"), 4, 1)

        form_layout.addWidget(self.input_cidade, 5, 0)
        form_layout.addWidget(self.input_referencia, 5, 1)

        # BOTÕES

        botoes_layout = QHBoxLayout()

        self.btn_limpar = QPushButton("Limpar")
        self.btn_salvar = QPushButton("+ Salvar Cliente")

        self.btn_salvar.clicked.connect(
            self.salvar_cliente
        )

        self.btn_limpar.clicked.connect(
            self.limpar_campos
        )

        botoes_layout.addStretch()
        botoes_layout.addWidget(self.btn_limpar)
        botoes_layout.addWidget(self.btn_salvar)

        form_layout.addLayout(
            botoes_layout,
            6,
            0,
            1,
            3
        )

        card.setLayout(form_layout)

        main_layout.addWidget(card)

        # ==================================================
        # TABELA
        # ==================================================

        self.tabela = QTableWidget()

        self.tabela.setColumnCount(8)

        self.tabela.setHorizontalHeaderLabels([
            "CPF/CNPJ",
            "Nome",
            "Telefone",
            "Endereço",
            "Número",
            "Bairro",
            "Cidade",
            "Referência"
        ])

        self.tabela.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.tabela.cellDoubleClicked.connect(
            self.carregar_cliente
        )

        main_layout.addWidget(self.tabela)

        self.setLayout(main_layout)

        self.atualizar_tabela()

        # BUSCA AUTOMÁTICA CPF

        self.input_cpf.editingFinished.connect(
            self.buscar_cliente_existente
        )

    # ==================================================
    # SALVAR CLIENTE
    # ==================================================

    def salvar_cliente(self):

        cpf = self.input_cpf.text().strip()

        if cpf == "":
            QMessageBox.warning(
                self,
                "CPF/CNPJ",
                "Informe o CPF/CNPJ."
            )
            return

        cliente_existente = buscar_cliente_por_cpf(cpf)

        if cliente_existente:
            QMessageBox.information(
                self,
                "Cliente já cadastrado",
                "Este CPF/CNPJ já existe."
            )
            return

        cliente = {
            "cpf_cnpj": cpf,
            "nome": self.input_nome.text(),
            "telefone": self.input_telefone.text(),
            "endereco": self.input_endereco.text(),
            "numero": self.input_numero.text(),
            "bairro": self.input_bairro.text(),
            "cidade": self.input_cidade.text(),
            "referencia": self.input_referencia.text()
        }

        salvar_cliente(cliente)

        QMessageBox.information(
            self,
            "Sucesso",
            "Cliente salvo com sucesso."
        )

        self.limpar_campos()

        self.atualizar_tabela()

    # ==================================================
    # ATUALIZAR TABELA
    # ==================================================

    def atualizar_tabela(self):

        clientes = listar_clientes()

        self.tabela.setRowCount(0)

        for linha, cliente in enumerate(clientes):

            self.tabela.insertRow(linha)

            self.tabela.setItem(
                linha,
                0,
                QTableWidgetItem(cliente[1])
            )

            self.tabela.setItem(
                linha,
                1,
                QTableWidgetItem(cliente[2])
            )

            self.tabela.setItem(
                linha,
                2,
                QTableWidgetItem(cliente[3])
            )

            endereco = cliente[4] if cliente[4] else ""

            self.tabela.setItem(
                linha,
                3,
                QTableWidgetItem(endereco)
            )

            numero = cliente[5] if cliente[5] else ""

            self.tabela.setItem(
                linha,
                4,
                QTableWidgetItem(numero)
            )

            bairro = cliente[6] if cliente[6] else ""

            self.tabela.setItem(
                linha,
                5,
                QTableWidgetItem(bairro)
            )

            cidade = cliente[7] if cliente[7] else ""

            self.tabela.setItem(
                linha,
                6,
                QTableWidgetItem(cidade)
            )

            referencia = cliente[8] if cliente[8] else ""

            self.tabela.setItem(
                linha,
                7,
                QTableWidgetItem(referencia)
            )

    # ==================================================
    # BUSCAR CLIENTE EXISTENTE
    # ==================================================

    def buscar_cliente_existente(self):

        cpf = self.input_cpf.text().strip()

        if cpf == "":
            return

        cliente = buscar_cliente_por_cpf(cpf)

        if not cliente:
            return

        self.input_nome.setText(cliente[2])
        self.input_telefone.setText(cliente[3])
        self.input_endereco.setText(cliente[4] or "")
        self.input_numero.setText(cliente[5] or "")
        self.input_bairro.setText(cliente[6] or "")
        self.input_cidade.setText(cliente[7] or "")
        self.input_referencia.setText(cliente[8] or "")

        QMessageBox.information(
            self,
            "Cliente encontrado",
            "Dados carregados automaticamente."
        )

    # ==================================================
    # CARREGAR CLIENTE
    # ==================================================

    def carregar_cliente(self, row):

        self.input_cpf.setText(
            self.tabela.item(row, 0).text()
        )

        self.input_nome.setText(
            self.tabela.item(row, 1).text()
        )

        self.input_telefone.setText(
            self.tabela.item(row, 2).text()
        )

        self.input_endereco.setText(
            self.tabela.item(row, 3).text()
        )

        self.input_numero.setText(
            self.tabela.item(row, 4).text()
        )

        self.input_bairro.setText(
            self.tabela.item(row, 5).text()
        )

        self.input_cidade.setText(
            self.tabela.item(row, 6).text()
        )

        self.input_referencia.setText(
            self.tabela.item(row, 7).text()
        )

    # ==================================================
    # LIMPAR
    # ==================================================

    def limpar_campos(self):

        self.input_cpf.clear()
        self.input_nome.clear()
        self.input_telefone.clear()

        self.input_endereco.clear()
        self.input_numero.clear()
        self.input_bairro.clear()

        self.input_cidade.clear()
        self.input_referencia.clear()

        self.input_cpf.setFocus()