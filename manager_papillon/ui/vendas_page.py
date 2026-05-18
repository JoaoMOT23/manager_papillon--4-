from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLineEdit, QPushButton, QFrame, QTextEdit, QTableWidget,
    QTableWidgetItem, QHeaderView, QComboBox, QMessageBox,
    QScrollArea, QInputDialog
)

from datetime import datetime

from utils.navegacao import configurar_enter

from services.cliente_service import buscar_cliente_por_cpf
from services.produto_service import buscar_produtos_por_termo

from services.os_service import (
    gerar_numero_os,
    salvar_os
)

from services.calculos import (
    texto_para_float,
    formatar_moeda,
    arredondar_para_050,
    calcular_area_m2,
    calcular_moldura_ml
)


class VendasPage(QWidget):

    def __init__(self):
        super().__init__()

        self.total_os = 0
        self.subtotal_os = 0
        self.cliente_id = None
        self.itens_os = []

        outer_layout = QHBoxLayout()
        outer_layout.setContentsMargins(10, 10, 10, 10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        scroll_content = QWidget()

        main_layout = QHBoxLayout()
        main_layout.setSpacing(10)

        left_card = QFrame()

        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(12)

        titulo = QLabel("OS Para Moldura / Orçamento")
        titulo.setObjectName("titulo_pagina")

        left_layout.addWidget(titulo)

        form_layout = QGridLayout()
        form_layout.setHorizontalSpacing(15)
        form_layout.setVerticalSpacing(8)

        self.input_os = QLineEdit()
        self.input_os.setText(gerar_numero_os())
        self.input_os.setReadOnly(True)

        self.input_cpf = QLineEdit()
        self.input_cliente = QLineEdit()
        self.input_telefone = QLineEdit()

        self.input_largura = QLineEdit()
        self.input_altura = QLineEdit()

        self.input_qtd_quadros = QLineEdit()
        self.input_qtd_quadros.setText("1")

        self.input_data_pedido = QLineEdit()
        self.input_data_pedido.setText(
            datetime.now().strftime("%d/%m/%Y")
        )

        self.input_data_entrega = QLineEdit()
        self.input_data_entrega.setPlaceholderText("Ex: 15/05/2026")

        self.combo_dia_entrega = QComboBox()
        self.combo_dia_entrega.addItems([
            "Segunda-feira",
            "Terça-feira",
            "Quarta-feira",
            "Quinta-feira",
            "Sexta-feira",
            "Sábado"
        ])

        self.label_endereco_cliente = QLabel("Endereço: --")

        campos = [
            self.input_os,
            self.input_cpf,
            self.input_cliente,
            self.input_telefone,
            self.input_largura,
            self.input_altura,
            self.input_qtd_quadros,
            self.input_data_pedido,
            self.input_data_entrega
        ]

        for campo in campos:
            campo.setMinimumHeight(34)

        self.combo_dia_entrega.setMinimumHeight(34)

        form_layout.addWidget(QLabel("OS"), 0, 0)
        form_layout.addWidget(self.input_os, 1, 0)

        form_layout.addWidget(QLabel("CPF/CNPJ"), 0, 1)
        form_layout.addWidget(self.input_cpf, 1, 1)

        form_layout.addWidget(QLabel("Cliente"), 0, 2)
        form_layout.addWidget(self.input_cliente, 1, 2)

        form_layout.addWidget(QLabel("Telefone"), 0, 3)
        form_layout.addWidget(self.input_telefone, 1, 3)

        form_layout.addWidget(QLabel("Largura (cm)"), 2, 0)
        form_layout.addWidget(self.input_largura, 3, 0)

        form_layout.addWidget(QLabel("Altura (cm)"), 2, 1)
        form_layout.addWidget(self.input_altura, 3, 1)

        form_layout.addWidget(QLabel("Qtd. quadros"), 2, 2)
        form_layout.addWidget(self.input_qtd_quadros, 3, 2)

        form_layout.addWidget(QLabel("Emissão"), 4, 0)
        form_layout.addWidget(self.input_data_pedido, 5, 0)

        form_layout.addWidget(QLabel("Data entrega"), 4, 1)
        form_layout.addWidget(self.input_data_entrega, 5, 1)

        form_layout.addWidget(QLabel("Dia entrega"), 4, 2)
        form_layout.addWidget(self.combo_dia_entrega, 5, 2)

        form_layout.addWidget(self.label_endereco_cliente, 6, 0, 1, 4)

        left_layout.addLayout(form_layout)

        item_box = QFrame()

        item_layout = QHBoxLayout()
        item_layout.setContentsMargins(12, 12, 12, 12)

        self.input_codigo = QLineEdit()
        self.input_codigo.setPlaceholderText(
            "Digite o item. Ex: EUCA, VIDRO, MOLD 045..."
        )

        btn_adicionar = QPushButton("Adicionar Item")
        btn_adicionar.clicked.connect(self.adicionar_produto_digitado)

        btn_limpar = QPushButton("Limpar Itens")
        btn_limpar.clicked.connect(self.limpar_itens)

        self.input_codigo.setMinimumHeight(34)

        item_layout.addWidget(QLabel("Item:"))
        item_layout.addWidget(self.input_codigo)
        item_layout.addWidget(btn_adicionar)
        item_layout.addWidget(btn_limpar)

        item_box.setLayout(item_layout)
        left_layout.addWidget(item_box)

        self.tabela = QTableWidget()
        self.tabela.setColumnCount(6)

        self.tabela.setHorizontalHeaderLabels([
            "Item",
            "Quant.",
            "Un",
            "Descrição",
            "Unitário",
            "Total"
        ])

        self.tabela.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabela.setMinimumHeight(260)

        left_layout.addWidget(self.tabela)

        left_layout.addWidget(QLabel("Observações para produção"))

        self.input_observacoes = QTextEdit()
        self.input_observacoes.setPlaceholderText(
            "Ex: paspatur off-white 5cm laterais e 3cm superior/inferior..."
        )
        self.input_observacoes.setMinimumHeight(90)

        left_layout.addWidget(self.input_observacoes)

        left_card.setLayout(left_layout)

        right_card = QFrame()
        right_card.setFixedWidth(320)

        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(15, 15, 15, 15)

        resumo_titulo = QLabel("Resumo da OS")
        resumo_titulo.setObjectName("titulo_resumo")

        self.label_dimensao = QLabel("Dimensão: --")
        self.label_area = QLabel("Área: --")
        self.label_moldura = QLabel("Moldura: --")
        self.label_subtotal = QLabel("Subtotal: R$ 0,00")

        self.label_total = QLabel("Total: R$ 0,00")
        self.label_total.setObjectName("label_total")

        right_layout.addWidget(resumo_titulo)
        right_layout.addWidget(self.label_dimensao)
        right_layout.addWidget(self.label_area)
        right_layout.addWidget(self.label_moldura)
        right_layout.addWidget(self.label_subtotal)
        right_layout.addWidget(self.label_total)

        right_layout.addStretch()

        btn_lancar = QPushButton("Gravar / Lançar OS")
        btn_lancar.setMinimumHeight(45)
        btn_lancar.clicked.connect(self.gravar_os)

        right_layout.addWidget(btn_lancar)

        right_card.setLayout(right_layout)

        main_layout.addWidget(left_card)
        main_layout.addWidget(right_card)

        scroll_content.setLayout(main_layout)
        scroll.setWidget(scroll_content)

        outer_layout.addWidget(scroll)

        self.setLayout(outer_layout)

        self.input_cpf.editingFinished.connect(self.buscar_cliente)

        configurar_enter(self.input_cpf, self.input_largura)
        configurar_enter(self.input_largura, self.input_altura)
        configurar_enter(self.input_altura, self.input_qtd_quadros)
        configurar_enter(self.input_qtd_quadros, self.input_codigo)

        self.input_codigo.returnPressed.connect(self.adicionar_produto_digitado)

    def buscar_cliente(self):
        cpf = self.input_cpf.text().strip()

        if cpf == "":
            return

        cliente = buscar_cliente_por_cpf(cpf)

        if not cliente:
            self.cliente_id = None
            self.input_cliente.clear()
            self.input_telefone.clear()
            self.label_endereco_cliente.setText("Endereço: cliente não encontrado")
            return

        self.cliente_id = cliente[0]

        self.input_cliente.setText(cliente[2])
        self.input_telefone.setText(cliente[3] or "")

        endereco = cliente[4] or ""
        numero = cliente[5] or ""
        bairro = cliente[6] or ""
        cidade = cliente[7] or ""

        self.label_endereco_cliente.setText(
            f"Endereço: {endereco}, {numero} - {bairro} - {cidade}"
        )

    def obter_medidas(self):
        largura = texto_para_float(self.input_largura.text())
        altura = texto_para_float(self.input_altura.text())
        qtd_quadros = texto_para_float(self.input_qtd_quadros.text(), 1)

        if largura <= 0 or altura <= 0:
            QMessageBox.warning(
                self,
                "Medidas inválidas",
                "Informe largura e altura."
            )
            return None

        if qtd_quadros <= 0:
            qtd_quadros = 1

        return largura, altura, qtd_quadros

    def adicionar_produto_digitado(self):
        termo = self.input_codigo.text().strip().upper()

        if termo == "":
            return

        produtos_encontrados = buscar_produtos_por_termo(termo)

        if len(produtos_encontrados) == 0:
            QMessageBox.warning(
                self,
                "Produto não encontrado",
                "Nenhum produto cadastrado foi encontrado com esse termo."
            )
            return

        if len(produtos_encontrados) == 1:
            self.adicionar_produto_do_banco(produtos_encontrados[0])
            self.input_codigo.clear()
            self.input_codigo.setFocus()
            return

        opcoes = []

        for produto in produtos_encontrados:
            referencia = produto[2] or produto[1]
            descricao = produto[3]
            tipo = produto[4]
            unidade = produto[5]
            preco = produto[6]

            opcoes.append(
                f"{referencia} | {descricao} | {tipo} | {unidade} | {formatar_moeda(preco)}"
            )

        escolha, ok = QInputDialog.getItem(
            self,
            "Selecionar produto",
            "Mais de um produto encontrado:",
            opcoes,
            0,
            False
        )

        if not ok:
            return

        indice = opcoes.index(escolha)
        produto = produtos_encontrados[indice]

        self.adicionar_produto_do_banco(produto)

        self.input_codigo.clear()
        self.input_codigo.setFocus()

    def adicionar_produto_do_banco(self, produto):
        medidas = self.obter_medidas()

        if medidas is None:
            return

        largura, altura, qtd_quadros = medidas

        produto_id = produto[0]
        referencia = produto[2] or produto[1]
        descricao = produto[3]
        tipo = produto[4]
        unidade = produto[5]
        preco_unitario = produto[6]

        if tipo == "Vidro" or tipo == "Fundo":
            qtd_material = calcular_area_m2(largura, altura) * qtd_quadros

        elif tipo == "Moldura":
            qtd_material = calcular_moldura_ml(largura, altura) * qtd_quadros

        else:
            qtd_material = qtd_quadros

        self.adicionar_item_na_tabela(
            produto_id,
            referencia,
            qtd_material,
            unidade,
            descricao,
            preco_unitario
        )

        area = calcular_area_m2(largura, altura) * qtd_quadros
        moldura = calcular_moldura_ml(largura, altura) * qtd_quadros

        self.label_dimensao.setText(
            f"Dimensão: {largura:.0f} x {altura:.0f} cm | Qtd: {qtd_quadros:.0f}"
        )

        self.label_area.setText(f"Área: {area:.3f} m²")
        self.label_moldura.setText(f"Moldura: {moldura:.2f} ML")

    def adicionar_item_na_tabela(
        self,
        produto_id,
        codigo,
        qtd,
        unidade,
        descricao,
        valor_unitario
    ):
        total_item = qtd * valor_unitario

        linha = self.tabela.rowCount()
        self.tabela.insertRow(linha)

        self.tabela.setItem(linha, 0, QTableWidgetItem(codigo))

        self.tabela.setItem(
            linha,
            1,
            QTableWidgetItem(f"{qtd:.3f}".replace(".", ","))
        )

        self.tabela.setItem(linha, 2, QTableWidgetItem(unidade))
        self.tabela.setItem(linha, 3, QTableWidgetItem(descricao))
        self.tabela.setItem(linha, 4, QTableWidgetItem(formatar_moeda(valor_unitario)))
        self.tabela.setItem(linha, 5, QTableWidgetItem(formatar_moeda(total_item)))

        self.itens_os.append({
            "produto_id": produto_id,
            "codigo": codigo,
            "descricao": descricao,
            "unidade": unidade,
            "quantidade": qtd,
            "valor_unitario": valor_unitario,
            "total": total_item
        })

        self.subtotal_os += total_item
        self.total_os = arredondar_para_050(self.subtotal_os)

        self.atualizar_totais()

    def atualizar_totais(self):
        self.label_subtotal.setText(
            f"Subtotal: {formatar_moeda(self.subtotal_os)}"
        )

        self.label_total.setText(
            f"Total: {formatar_moeda(self.total_os)}"
        )

    def limpar_itens(self):
        self.tabela.setRowCount(0)

        self.itens_os = []
        self.subtotal_os = 0
        self.total_os = 0

        self.label_subtotal.setText("Subtotal: R$ 0,00")
        self.label_total.setText("Total: R$ 0,00")
        self.label_dimensao.setText("Dimensão: --")
        self.label_area.setText("Área: --")
        self.label_moldura.setText("Moldura: --")

    def gravar_os(self):
        if len(self.itens_os) == 0:
            QMessageBox.warning(
                self,
                "OS sem itens",
                "Adicione pelo menos um item antes de gravar."
            )
            return

        medidas = self.obter_medidas()

        if medidas is None:
            return

        largura, altura, qtd_quadros = medidas

        os_dados = {
            "numero_os": self.input_os.text(),
            "cliente_id": self.cliente_id,
            "cpf_cnpj": self.input_cpf.text().strip(),
            "cliente_nome": self.input_cliente.text().strip(),
            "telefone": self.input_telefone.text().strip(),
            "largura": largura,
            "altura": altura,
            "quantidade_quadros": qtd_quadros,
            "data_pedido": self.input_data_pedido.text().strip(),
            "data_entrega": self.input_data_entrega.text().strip(),
            "dia_entrega": self.combo_dia_entrega.currentText(),
            "endereco_resumo": self.label_endereco_cliente.text(),
            "observacoes": self.input_observacoes.toPlainText(),
            "status": "Aberta",
            "subtotal": self.subtotal_os,
            "total": self.total_os
        }

        salvar_os(os_dados, self.itens_os)

        QMessageBox.information(
            self,
            "OS gravada",
            f"OS {self.input_os.text()} gravada com sucesso."
        )

        self.nova_os()

    def nova_os(self):
        self.input_os.setText(gerar_numero_os())

        self.input_cpf.clear()
        self.input_cliente.clear()
        self.input_telefone.clear()
        self.input_largura.clear()
        self.input_altura.clear()
        self.input_qtd_quadros.setText("1")
        self.input_data_pedido.setText(datetime.now().strftime("%d/%m/%Y"))
        self.input_data_entrega.clear()
        self.label_endereco_cliente.setText("Endereço: --")
        self.input_observacoes.clear()

        self.cliente_id = None

        self.limpar_itens()

        self.input_cpf.setFocus()