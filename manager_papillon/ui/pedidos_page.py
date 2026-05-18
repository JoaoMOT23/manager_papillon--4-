from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt


class PedidosPage(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        titulo = QLabel("Tela de Pedidos")
        titulo.setAlignment(Qt.AlignCenter)

        layout.addWidget(titulo)

        self.setLayout(layout)
