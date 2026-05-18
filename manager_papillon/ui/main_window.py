from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QStackedWidget
)

from PySide6.QtCore import Qt

from ui.dashboard_page import DashboardPage
from ui.clientes_page import ClientesPage
from ui.estoque_page import EstoquePage
from ui.vendas_page import VendasPage
from ui.pedidos_page import PedidosPage
from ui.caixa_page import CaixaPage


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Manager 2.0 - Papillon Molduras")
        self.resize(1280, 720)

        container = QWidget()
        self.setCentralWidget(container)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── Topbar ────────────────────────────────────────────
        topbar = QFrame()
        topbar.setFixedHeight(70)
        topbar.setObjectName("topbar")

        topbar_layout = QHBoxLayout()
        topbar_layout.setContentsMargins(20, 0, 20, 0)

        btn_dashboard = QPushButton("Dashboard")
        btn_clientes  = QPushButton("Clientes")
        btn_estoque   = QPushButton("Estoque")
        btn_vendas    = QPushButton("Vendas")
        btn_pedidos   = QPushButton("Pedidos")
        btn_caixa     = QPushButton("💰  Caixa")

        botoes_menu = [btn_dashboard, btn_clientes, btn_estoque, btn_vendas, btn_pedidos]

        for botao in botoes_menu:
            botao.setCursor(Qt.PointingHandCursor)
            botao.setObjectName("botao_menu")
            topbar_layout.addWidget(botao)

        btn_caixa.setCursor(Qt.PointingHandCursor)
        btn_caixa.setObjectName("botao_menu_caixa")
        topbar_layout.addWidget(btn_caixa)

        topbar_layout.addStretch()

        perfil = QLabel("👤  Papillon")
        perfil.setObjectName("label_usuario")
        topbar_layout.addWidget(perfil)

        topbar.setLayout(topbar_layout)

        # ── Páginas ───────────────────────────────────────────
        self.pages = QStackedWidget()

        self.dashboard_page = DashboardPage()
        self.clientes_page  = ClientesPage()
        self.estoque_page   = EstoquePage()
        self.vendas_page    = VendasPage()
        self.pedidos_page   = PedidosPage()
        self.caixa_page     = CaixaPage()

        self.pages.addWidget(self.dashboard_page)   # 0
        self.pages.addWidget(self.clientes_page)    # 1
        self.pages.addWidget(self.estoque_page)     # 2
        self.pages.addWidget(self.vendas_page)      # 3
        self.pages.addWidget(self.pedidos_page)     # 4
        self.pages.addWidget(self.caixa_page)       # 5

        # ── Conexões ──────────────────────────────────────────
        btn_dashboard.clicked.connect(lambda: self.abrir_pagina(0))
        btn_clientes.clicked.connect(lambda: self.abrir_pagina(1))
        btn_estoque.clicked.connect(lambda: self.abrir_pagina(2))
        btn_vendas.clicked.connect(lambda: self.abrir_pagina(3))
        btn_pedidos.clicked.connect(lambda: self.abrir_pagina(4))
        btn_caixa.clicked.connect(lambda: self.abrir_pagina(5))

        main_layout.addWidget(topbar)
        main_layout.addWidget(self.pages)

        container.setLayout(main_layout)

    def abrir_pagina(self, indice):
        self.pages.setCurrentIndex(indice)

        if indice == 0:
            self.dashboard_page.carregar_dados()

        if indice == 5:
            self.caixa_page.carregar_dados()
