import sys

from PySide6.QtWidgets import QApplication

from database.conexao import criar_tabelas
from ui.main_window import MainWindow


criar_tabelas()

app = QApplication(sys.argv)

with open("styles/style.qss", "r", encoding="utf-8") as arquivo:
    app.setStyleSheet(arquivo.read())

window = MainWindow()
window.show()

sys.exit(app.exec())