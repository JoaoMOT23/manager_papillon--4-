from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QLineEdit, QComboBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox,
    QDialog, QFormLayout, QDialogButtonBox, QSplitter,
    QGroupBox,
)
from PySide6.QtCore import Qt

from services.maquina_service import (
    listar_maquinas, cadastrar_maquina, excluir_maquina,
    listar_bandeiras, adicionar_bandeira, excluir_bandeira,
    BANDEIRAS_PADRAO,
)


# ─────────────────────────────────────────────────────────────────────────────
class DialogNovaMaquina(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nova Máquina de Cartão")
        self.setMinimumWidth(380)

        form = QFormLayout()
        form.setSpacing(14)
        form.setContentsMargins(20, 20, 20, 10)

        self.campo_marca = QLineEdit()
        self.campo_marca.setPlaceholderText("Ex: Stone, Cielo, Getnet, PagSeguro...")

        self.campo_modelo = QLineEdit()
        self.campo_modelo.setPlaceholderText("Ex: D195, Smart, Link  (opcional)")

        form.addRow("Marca *:", self.campo_marca)
        form.addRow("Modelo:", self.campo_modelo)

        botoes = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        botoes.button(QDialogButtonBox.Ok).setText("Cadastrar")
        botoes.button(QDialogButtonBox.Cancel).setText("Cancelar")
        botoes.accepted.connect(self._validar)
        botoes.rejected.connect(self.reject)

        root = QVBoxLayout()
        root.addLayout(form)
        root.addWidget(botoes)
        self.setLayout(root)

    def _validar(self):
        if not self.campo_marca.text().strip():
            QMessageBox.warning(self, "Atenção", "Informe a marca da máquina.")
            return
        self.accept()

    def dados(self):
        return self.campo_marca.text().strip(), self.campo_modelo.text().strip()


# ─────────────────────────────────────────────────────────────────────────────
class MaquinaPage(QWidget):

    def __init__(self):
        super().__init__()
        self._maquina_id   = None   # ID da máquina selecionada
        self._maquina_nome = ""
        self._construir_ui()
        self.carregar_maquinas()

    # ── Construção da UI ──────────────────────────────────────────────────────
    def _construir_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        lbl = QLabel("⚙️  Máquinas de Cartão e Bandeiras")
        lbl.setObjectName("titulo_pagina")
        root.addWidget(lbl)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)

        # ── Lado esquerdo: Máquinas ───────────────────────
        esq = QFrame()
        esq.setObjectName("card_caixa")
        vl = QVBoxLayout(esq)
        vl.setContentsMargins(12, 12, 12, 12)
        vl.setSpacing(8)

        grp = QGroupBox("Máquinas Cadastradas")
        grp.setFlat(True)
        gl = QVBoxLayout(grp)
        gl.setSpacing(8)

        self.tbl_maquinas = QTableWidget(0, 3)
        self.tbl_maquinas.setHorizontalHeaderLabels(["ID", "Marca", "Modelo"])
        hh = self.tbl_maquinas.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        self.tbl_maquinas.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl_maquinas.setSelectionMode(QTableWidget.SingleSelection)
        self.tbl_maquinas.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tbl_maquinas.setMinimumHeight(220)
        self.tbl_maquinas.itemSelectionChanged.connect(self._selecionar_maquina)

        hl_maq = QHBoxLayout()
        btn_add = QPushButton("＋ Nova Máquina")
        btn_add.setObjectName("btn_nova_transacao")
        btn_add.setCursor(Qt.PointingHandCursor)
        btn_add.clicked.connect(self._nova_maquina)

        btn_del = QPushButton("🗑 Excluir")
        btn_del.setObjectName("btn_excluir_linha")
        btn_del.setCursor(Qt.PointingHandCursor)
        btn_del.clicked.connect(self._excluir_maquina)

        hl_maq.addWidget(btn_add)
        hl_maq.addWidget(btn_del)

        gl.addWidget(self.tbl_maquinas)
        gl.addLayout(hl_maq)

        vl.addWidget(grp)
        splitter.addWidget(esq)

        # ── Lado direito: Bandeiras ───────────────────────
        dir_ = QFrame()
        dir_.setObjectName("card_caixa")
        vr = QVBoxLayout(dir_)
        vr.setContentsMargins(12, 12, 12, 12)
        vr.setSpacing(8)

        self.lbl_maq_sel = QLabel("← Selecione uma máquina")
        self.lbl_maq_sel.setObjectName("titulo_resumo")
        vr.addWidget(self.lbl_maq_sel)

        grp_b = QGroupBox("Bandeiras Aceitas")
        grp_b.setFlat(True)
        gb = QVBoxLayout(grp_b)
        gb.setSpacing(8)

        self.tbl_bandeiras = QTableWidget(0, 3)
        self.tbl_bandeiras.setHorizontalHeaderLabels(["ID", "Bandeira", "Tipo"])
        hb = self.tbl_bandeiras.horizontalHeader()
        hb.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hb.setSectionResizeMode(1, QHeaderView.Stretch)
        hb.setSectionResizeMode(2, QHeaderView.Stretch)
        self.tbl_bandeiras.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl_bandeiras.setSelectionMode(QTableWidget.SingleSelection)
        self.tbl_bandeiras.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tbl_bandeiras.setMinimumHeight(220)

        # Formulário de nova bandeira
        hl_add = QHBoxLayout()
        self.combo_bandeira = QComboBox()
        self.combo_bandeira.setEditable(True)
        bandeiras_unicas = sorted(set(b for b, _ in BANDEIRAS_PADRAO))
        self.combo_bandeira.addItems(bandeiras_unicas)
        self.combo_bandeira.setCurrentIndex(-1)
        self.combo_bandeira.lineEdit().setPlaceholderText("Bandeira...")

        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems(["Crédito", "Débito", "Voucher", "Pix"])

        btn_add_b = QPushButton("＋ Adicionar")
        btn_add_b.setObjectName("btn_nova_transacao")
        btn_add_b.setCursor(Qt.PointingHandCursor)
        btn_add_b.clicked.connect(self._adicionar_bandeira)

        btn_del_b = QPushButton("🗑")
        btn_del_b.setObjectName("btn_excluir_linha")
        btn_del_b.setCursor(Qt.PointingHandCursor)
        btn_del_b.setToolTip("Excluir bandeira selecionada")
        btn_del_b.clicked.connect(self._excluir_bandeira)

        hl_add.addWidget(self.combo_bandeira, 3)
        hl_add.addWidget(self.combo_tipo, 2)
        hl_add.addWidget(btn_add_b, 2)
        hl_add.addWidget(btn_del_b, 1)

        gb.addWidget(self.tbl_bandeiras)
        gb.addLayout(hl_add)

        vr.addWidget(grp_b)
        splitter.addWidget(dir_)
        splitter.setSizes([380, 500])

        root.addWidget(splitter)

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _preencher_tabela(self, tabela, linhas):
        tabela.setRowCount(0)
        for dados in linhas:
            r = tabela.rowCount()
            tabela.insertRow(r)
            for c, val in enumerate(dados):
                item = QTableWidgetItem(str(val) if val is not None else "")
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                tabela.setItem(r, c, item)

    # ── Máquinas ──────────────────────────────────────────────────────────────
    def carregar_maquinas(self):
        try:
            maquinas = listar_maquinas()
            self._preencher_tabela(
                self.tbl_maquinas,
                [(m[0], m[1], m[2] or "") for m in maquinas]
            )
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao carregar máquinas:\n{e}")

    def _nova_maquina(self):
        dlg = DialogNovaMaquina(self)
        if dlg.exec() == QDialog.Accepted:
            marca, modelo = dlg.dados()
            try:
                cadastrar_maquina(marca, modelo)
                self.carregar_maquinas()
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao cadastrar:\n{e}")

    def _excluir_maquina(self):
        linha = self.tbl_maquinas.currentRow()
        if linha < 0:
            QMessageBox.warning(self, "Atenção", "Selecione uma máquina para excluir.")
            return
        mid   = int(self.tbl_maquinas.item(linha, 0).text())
        marca = self.tbl_maquinas.item(linha, 1).text()
        resp  = QMessageBox.question(
            self, "Confirmar",
            f"Excluir a máquina \"{marca}\" e todas as bandeiras dela?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            try:
                excluir_maquina(mid)
                self._maquina_id = None
                self.lbl_maq_sel.setText("← Selecione uma máquina")
                self.tbl_bandeiras.setRowCount(0)
                self.carregar_maquinas()
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao excluir:\n{e}")

    def _selecionar_maquina(self):
        linha = self.tbl_maquinas.currentRow()
        if linha < 0:
            return
        item_id = self.tbl_maquinas.item(linha, 0)
        if not item_id:
            return
        self._maquina_id   = int(item_id.text())
        self._maquina_nome = self.tbl_maquinas.item(linha, 1).text()
        self.lbl_maq_sel.setText(f"Bandeiras da máquina: {self._maquina_nome}")
        self._carregar_bandeiras()

    # ── Bandeiras ─────────────────────────────────────────────────────────────
    def _carregar_bandeiras(self):
        if not self._maquina_id:
            return
        try:
            bandeiras = listar_bandeiras(self._maquina_id)
            self._preencher_tabela(self.tbl_bandeiras, bandeiras)
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao carregar bandeiras:\n{e}")

    def _adicionar_bandeira(self):
        if not self._maquina_id:
            QMessageBox.warning(self, "Atenção", "Selecione uma máquina primeiro.")
            return
        bandeira = self.combo_bandeira.currentText().strip()
        tipo     = self.combo_tipo.currentText()
        if not bandeira:
            QMessageBox.warning(self, "Atenção", "Informe o nome da bandeira.")
            return
        try:
            adicionar_bandeira(self._maquina_id, bandeira, tipo)
            self.combo_bandeira.setCurrentIndex(-1)
            self.combo_bandeira.lineEdit().clear()
            self._carregar_bandeiras()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao adicionar bandeira:\n{e}")

    def _excluir_bandeira(self):
        linha = self.tbl_bandeiras.currentRow()
        if linha < 0:
            QMessageBox.warning(self, "Atenção", "Selecione uma bandeira para excluir.")
            return
        bid = int(self.tbl_bandeiras.item(linha, 0).text())
        try:
            excluir_bandeira(bid)
            self._carregar_bandeiras()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao excluir bandeira:\n{e}")
