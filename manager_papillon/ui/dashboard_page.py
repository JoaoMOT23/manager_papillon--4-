from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QPushButton
)

from services.os_service import (
    listar_os,
    resumo_por_dia_entrega,
    contar_os_abertas,
    contar_os_prontas
)

from services.calculos import formatar_moeda


class DashboardPage(QWidget):

    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        topo_layout = QHBoxLayout()

        titulo = QLabel("Dashboard / Controle de Produção")
        titulo.setObjectName("titulo_pagina")

        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.clicked.connect(self.carregar_dados)

        topo_layout.addWidget(titulo)
        topo_layout.addStretch()
        topo_layout.addWidget(btn_atualizar)

        main_layout.addLayout(topo_layout)

        cards_layout = QHBoxLayout()

        self.card_abertas = self.criar_card("OS Abertas", "0")
        self.card_prontas = self.criar_card("OS Prontas", "0")
        self.card_total_dias = self.criar_card("Dias com serviço", "0")

        cards_layout.addWidget(self.card_abertas)
        cards_layout.addWidget(self.card_prontas)
        cards_layout.addWidget(self.card_total_dias)

        main_layout.addLayout(cards_layout)

        resumo_titulo = QLabel("Carga de serviços por entrega")
        resumo_titulo.setObjectName("titulo_resumo")

        main_layout.addWidget(resumo_titulo)

        self.tabela_resumo = QTableWidget()
        self.tabela_resumo.setColumnCount(3)
        self.tabela_resumo.setHorizontalHeaderLabels([
            "Dia da entrega",
            "Data da entrega",
            "Qtd. serviços"
        ])

        self.tabela_resumo.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.tabela_resumo.setMinimumHeight(160)

        main_layout.addWidget(self.tabela_resumo)

        os_titulo = QLabel("Últimas OS lançadas")
        os_titulo.setObjectName("titulo_resumo")

        main_layout.addWidget(os_titulo)

        self.tabela_os = QTableWidget()
        self.tabela_os.setColumnCount(8)
        self.tabela_os.setHorizontalHeaderLabels([
            "OS",
            "Cliente",
            "Telefone",
            "Medida",
            "Qtd",
            "Entrega",
            "Status",
            "Total"
        ])

        self.tabela_os.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.tabela_os.setMinimumHeight(280)

        main_layout.addWidget(self.tabela_os)

        self.setLayout(main_layout)

        self.carregar_dados()

    def criar_card(self, titulo, valor):
        card = QFrame()

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)

        label_titulo = QLabel(titulo)
        label_titulo.setObjectName("titulo_resumo")

        label_valor = QLabel(valor)
        label_valor.setObjectName("label_total")

        layout.addWidget(label_titulo)
        layout.addWidget(label_valor)

        card.setLayout(layout)

        return card

    def carregar_dados(self):
        total_abertas = contar_os_abertas()
        total_prontas = contar_os_prontas()
        resumo = resumo_por_dia_entrega()

        self.card_abertas.layout().itemAt(1).widget().setText(str(total_abertas))
        self.card_prontas.layout().itemAt(1).widget().setText(str(total_prontas))
        self.card_total_dias.layout().itemAt(1).widget().setText(str(len(resumo)))

        self.tabela_resumo.setRowCount(0)

        for item in resumo:
            linha = self.tabela_resumo.rowCount()
            self.tabela_resumo.insertRow(linha)

            dia_entrega = item[0] or "--"
            data_entrega = item[1] or "--"
            quantidade = str(item[2])

            self.tabela_resumo.setItem(linha, 0, QTableWidgetItem(dia_entrega))
            self.tabela_resumo.setItem(linha, 1, QTableWidgetItem(data_entrega))
            self.tabela_resumo.setItem(linha, 2, QTableWidgetItem(quantidade))

        ordens = listar_os()

        self.tabela_os.setRowCount(0)

        for os in ordens:
            linha = self.tabela_os.rowCount()
            self.tabela_os.insertRow(linha)

            numero_os = os[1] or ""
            cliente = os[2] or ""
            telefone = os[3] or ""
            largura = os[4] or 0
            altura = os[5] or 0
            qtd = os[6] or 0
            data_entrega = os[8] or ""
            dia_entrega = os[9] or ""
            status = os[10] or ""
            total = os[11] or 0

            medida = f"{largura:.0f} x {altura:.0f}"

            entrega = f"{dia_entrega} - {data_entrega}"

            valores = [
                numero_os,
                cliente,
                telefone,
                medida,
                str(qtd),
                entrega,
                status,
                formatar_moeda(total)
            ]

            for coluna, valor in enumerate(valores):
                self.tabela_os.setItem(
                    linha,
                    coluna,
                    QTableWidgetItem(valor)
                )