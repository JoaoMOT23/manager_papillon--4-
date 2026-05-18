import os
import subprocess
import sys
from datetime import date

from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QLineEdit, QComboBox, QMessageBox, QDialog, QFormLayout,
    QDialogButtonBox, QDateEdit, QDoubleSpinBox, QTabWidget,
    QGroupBox, QRadioButton, QButtonGroup,
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor

from services.caixa_service import (
    registrar_transacao, listar_transacoes, resumo_caixa, excluir_transacao,
)
from services.relatorio_service import gerar_relatorio_excel
from services.calculos import formatar_moeda
from ui.maquina_page import MaquinaPage


# ─────────────────────────────────────────────────────────────────────────────
# Diálogo — Nova Transação
# ─────────────────────────────────────────────────────────────────────────────
class DialogTransacao(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nova Transação")
        self.setMinimumWidth(420)

        layout = QFormLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        self.campo_descricao = QLineEdit()
        self.campo_descricao.setPlaceholderText("Ex: Pagamento OS #000123")

        self.campo_valor = QDoubleSpinBox()
        self.campo_valor.setPrefix("R$ ")
        self.campo_valor.setDecimals(2)
        self.campo_valor.setMaximum(999999.99)
        self.campo_valor.setMinimum(0.01)
        self.campo_valor.setSingleStep(10.0)

        self.combo_pagamento = QComboBox()
        self.combo_pagamento.addItems(["Dinheiro", "Cartao", "Pix"])

        self.combo_operacao = QComboBox()
        self.combo_operacao.addItems(["Entrada", "Saida"])

        layout.addRow("Descrição:", self.campo_descricao)
        layout.addRow("Valor:", self.campo_valor)
        layout.addRow("Forma de Pagamento:", self.combo_pagamento)
        layout.addRow("Tipo:", self.combo_operacao)

        botoes = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        botoes.accepted.connect(self._validar)
        botoes.rejected.connect(self.reject)
        botoes.button(QDialogButtonBox.Ok).setText("Registrar")
        botoes.button(QDialogButtonBox.Cancel).setText("Cancelar")

        vbox = QVBoxLayout()
        vbox.addLayout(layout)
        vbox.addWidget(botoes)
        self.setLayout(vbox)

    def _validar(self):
        if not self.campo_descricao.text().strip():
            QMessageBox.warning(self, "Atenção", "Informe a descrição.")
            return
        self.accept()

    def obter_dados(self):
        return {
            "descricao":      self.campo_descricao.text().strip(),
            "valor":          self.campo_valor.value(),
            "tipo_pagamento": self.combo_pagamento.currentText(),
            "tipo_operacao":  self.combo_operacao.currentText(),
        }


# ─────────────────────────────────────────────────────────────────────────────
# Aba Lançamentos
# ─────────────────────────────────────────────────────────────────────────────
class AbaLancamentos(QWidget):
    def __init__(self):
        super().__init__()
        self._usar_filtro = True
        self._construir_ui()
        self.carregar_dados()

    def _construir_ui(self):
        main = QVBoxLayout()
        main.setContentsMargins(16, 16, 16, 16)
        main.setSpacing(14)

        # Botões topo
        topo = QHBoxLayout()
        btn_nova = QPushButton("＋  Nova Transação")
        btn_nova.setObjectName("btn_nova_transacao")
        btn_nova.setCursor(Qt.PointingHandCursor)
        btn_nova.clicked.connect(self.abrir_dialog_transacao)
        btn_atualizar = QPushButton("↻  Atualizar")
        btn_atualizar.setCursor(Qt.PointingHandCursor)
        btn_atualizar.clicked.connect(self.carregar_dados)
        topo.addStretch()
        topo.addWidget(btn_nova)
        topo.addWidget(btn_atualizar)
        main.addLayout(topo)

        # Filtro de datas
        filtro_frame = QFrame()
        filtro_frame.setObjectName("filtro_frame")
        fl = QHBoxLayout()
        fl.setContentsMargins(12, 8, 12, 8)
        self.data_inicio = QDateEdit()
        self.data_inicio.setCalendarPopup(True)
        self.data_inicio.setDate(QDate.currentDate().addDays(-30))
        self.data_inicio.setDisplayFormat("dd/MM/yyyy")
        self.data_fim = QDateEdit()
        self.data_fim.setCalendarPopup(True)
        self.data_fim.setDate(QDate.currentDate())
        self.data_fim.setDisplayFormat("dd/MM/yyyy")
        btn_filtrar = QPushButton("Filtrar")
        btn_filtrar.setCursor(Qt.PointingHandCursor)
        btn_filtrar.clicked.connect(self.carregar_dados)
        btn_limpar = QPushButton("Mostrar Tudo")
        btn_limpar.setCursor(Qt.PointingHandCursor)
        btn_limpar.clicked.connect(self.limpar_filtro)
        fl.addWidget(QLabel("De:"))
        fl.addWidget(self.data_inicio)
        fl.addWidget(QLabel("Até:"))
        fl.addWidget(self.data_fim)
        fl.addWidget(btn_filtrar)
        fl.addWidget(btn_limpar)
        fl.addStretch()
        filtro_frame.setLayout(fl)
        main.addWidget(filtro_frame)

        # Cards resumo
        cards = QHBoxLayout()
        cards.setSpacing(12)
        self.card_dinheiro = self._card("💵  Dinheiro", "#63d471")
        self.card_cartao   = self._card("💳  Cartão",   "#56aaff")
        self.card_pix      = self._card("⚡  Pix",      "#a56bff")
        self.card_saidas   = self._card("📤  Saídas",   "#ff6b6b")
        self.card_saldo    = self._card("🏦  Saldo",    "#f0c040")
        for c in [self.card_dinheiro, self.card_cartao, self.card_pix,
                  self.card_saidas, self.card_saldo]:
            cards.addWidget(c)
        main.addLayout(cards)

        # Tabela
        lbl = QLabel("Lançamentos")
        lbl.setObjectName("titulo_resumo")
        main.addWidget(lbl)

        self.tabela = QTableWidget()
        self.tabela.setColumnCount(7)
        self.tabela.setHorizontalHeaderLabels(
            ["ID", "Data/Hora", "Descrição", "Pagamento", "Tipo", "Valor", "Ações"]
        )
        self.tabela.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setMinimumHeight(320)
        main.addWidget(self.tabela)

        self.setLayout(main)

    def _card(self, titulo, cor):
        card = QFrame()
        card.setObjectName("card_caixa")
        vl = QVBoxLayout()
        vl.setContentsMargins(14, 14, 14, 14)
        lbl_t = QLabel(titulo)
        lbl_t.setObjectName("titulo_resumo")
        lbl_v = QLabel("R$ 0,00")
        lbl_v.setObjectName("label_total")
        lbl_v.setStyleSheet(f"color: {cor};")
        vl.addWidget(lbl_t)
        vl.addWidget(lbl_v)
        card.setLayout(vl)
        card._lbl = lbl_v
        return card

    def limpar_filtro(self):
        self._usar_filtro = False
        self.carregar_dados()
        self._usar_filtro = True

    def carregar_dados(self):
        if self._usar_filtro:
            di = self.data_inicio.date().toString("yyyy-MM-dd")
            df = self.data_fim.date().toString("yyyy-MM-dd")
            transacoes = listar_transacoes(di, df)
            resumo     = resumo_caixa(di, df)
        else:
            transacoes = listar_transacoes()
            resumo     = resumo_caixa()

        self.card_dinheiro._lbl.setText(formatar_moeda(resumo["dinheiro"]))
        self.card_cartao._lbl.setText(formatar_moeda(resumo["cartao"]))
        self.card_pix._lbl.setText(formatar_moeda(resumo["pix"]))
        self.card_saidas._lbl.setText(formatar_moeda(resumo["total_saida"]))
        self.card_saldo._lbl.setText(formatar_moeda(resumo["saldo"]))

        self.tabela.setRowCount(0)
        for t in transacoes:
            tid, data_hora, descricao, valor, tipo_pag, tipo_op, os_id = t
            linha = self.tabela.rowCount()
            self.tabela.insertRow(linha)
            self.tabela.setItem(linha, 0, QTableWidgetItem(str(tid)))
            self.tabela.setItem(linha, 1, QTableWidgetItem(data_hora or ""))
            self.tabela.setItem(linha, 2, QTableWidgetItem(descricao or ""))
            self.tabela.setItem(linha, 3, QTableWidgetItem(tipo_pag or ""))
            self.tabela.setItem(linha, 4, QTableWidgetItem(tipo_op or ""))
            iv = QTableWidgetItem(formatar_moeda(valor))
            iv.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            iv.setForeground(QColor("#63d471") if tipo_op == "Entrada" else QColor("#ff6b6b"))
            self.tabela.setItem(linha, 5, iv)
            btn = QPushButton("🗑")
            btn.setObjectName("btn_excluir_linha")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _, i=tid: self._confirmar_exclusao(i))
            self.tabela.setCellWidget(linha, 6, btn)

    def abrir_dialog_transacao(self):
        dlg = DialogTransacao(self)
        if dlg.exec() == QDialog.Accepted:
            d = dlg.obter_dados()
            registrar_transacao(d["descricao"], d["valor"],
                                d["tipo_pagamento"], d["tipo_operacao"])
            self.carregar_dados()

    def _confirmar_exclusao(self, tid):
        resp = QMessageBox.question(
            self, "Excluir", f"Excluir lançamento #{tid}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if resp == QMessageBox.Yes:
            excluir_transacao(tid)
            self.carregar_dados()


# ─────────────────────────────────────────────────────────────────────────────
# Aba Relatório Excel
# ─────────────────────────────────────────────────────────────────────────────
class AbaRelatorio(QWidget):
    def __init__(self):
        super().__init__()
        self._construir_ui()

    def _construir_ui(self):
        main = QVBoxLayout()
        main.setContentsMargins(24, 24, 24, 24)
        main.setSpacing(20)

        titulo = QLabel("📊  Gerar Relatório Excel")
        titulo.setObjectName("titulo_pagina")
        main.addWidget(titulo)

        # Card de opções
        card = QFrame()
        card.setObjectName("card_caixa")
        vl = QVBoxLayout()
        vl.setContentsMargins(20, 20, 20, 20)
        vl.setSpacing(18)

        # Período
        grp_periodo = QGroupBox("Período do Relatório")
        grp_periodo.setFlat(True)
        hl_periodo = QHBoxLayout()
        self.radio_dia = QRadioButton("Dia específico")
        self.radio_mes = QRadioButton("Mês completo")
        self.radio_personalizado = QRadioButton("Personalizado")
        self.radio_dia.setChecked(True)
        bg = QButtonGroup(self)
        bg.addButton(self.radio_dia)
        bg.addButton(self.radio_mes)
        bg.addButton(self.radio_personalizado)
        hl_periodo.addWidget(self.radio_dia)
        hl_periodo.addWidget(self.radio_mes)
        hl_periodo.addWidget(self.radio_personalizado)
        hl_periodo.addStretch()
        grp_periodo.setLayout(hl_periodo)
        vl.addWidget(grp_periodo)

        # Datas
        grp_datas = QGroupBox("Datas")
        grp_datas.setFlat(True)
        fl_datas = QFormLayout()
        fl_datas.setSpacing(10)

        self.data_rel_inicio = QDateEdit()
        self.data_rel_inicio.setCalendarPopup(True)
        self.data_rel_inicio.setDate(QDate.currentDate())
        self.data_rel_inicio.setDisplayFormat("dd/MM/yyyy")

        self.data_rel_fim = QDateEdit()
        self.data_rel_fim.setCalendarPopup(True)
        self.data_rel_fim.setDate(QDate.currentDate())
        self.data_rel_fim.setDisplayFormat("dd/MM/yyyy")
        self.data_rel_fim.setEnabled(False)

        fl_datas.addRow("Data início:", self.data_rel_inicio)
        fl_datas.addRow("Data fim:",    self.data_rel_fim)
        grp_datas.setLayout(fl_datas)
        vl.addWidget(grp_datas)

        # Atualiza data_fim conforme radio
        self.radio_dia.toggled.connect(self._ajustar_datas)
        self.radio_mes.toggled.connect(self._ajustar_datas)
        self.radio_personalizado.toggled.connect(self._ajustar_datas)

        # Botão gerar
        btn_gerar = QPushButton("📥  Gerar Relatório Excel")
        btn_gerar.setObjectName("btn_nova_transacao")
        btn_gerar.setMinimumHeight(44)
        btn_gerar.setCursor(Qt.PointingHandCursor)
        btn_gerar.clicked.connect(self._gerar)
        vl.addWidget(btn_gerar)

        self.lbl_status = QLabel("")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet("color: #63d471; font-size: 13px;")
        vl.addWidget(self.lbl_status)

        vl.addStretch()
        card.setLayout(vl)
        main.addWidget(card)
        main.addStretch()
        self.setLayout(main)

    def _ajustar_datas(self):
        if self.radio_dia.isChecked():
            self.data_rel_fim.setEnabled(False)
            self.data_rel_fim.setDate(self.data_rel_inicio.date())
        elif self.radio_mes.isChecked():
            self.data_rel_fim.setEnabled(False)
            d = self.data_rel_inicio.date()
            import calendar
            ultimo = calendar.monthrange(d.year(), d.month())[1]
            self.data_rel_inicio.setDate(QDate(d.year(), d.month(), 1))
            self.data_rel_fim.setDate(QDate(d.year(), d.month(), ultimo))
        else:
            self.data_rel_fim.setEnabled(True)

    def _gerar(self):
        di = self.data_rel_inicio.date().toString("yyyy-MM-dd")
        df = self.data_rel_inicio.date().toString("yyyy-MM-dd") \
            if self.radio_dia.isChecked() \
            else self.data_rel_fim.date().toString("yyyy-MM-dd")

        periodo = "dia" if self.radio_dia.isChecked() else "mes"

        try:
            caminho = gerar_relatorio_excel(periodo, di, df)
            self.lbl_status.setText(f"✅ Arquivo salvo em:\n{caminho}")
            self.lbl_status.setStyleSheet("color: #63d471; font-size: 13px;")
            # Abre a pasta no explorador de arquivos
            pasta = os.path.dirname(caminho)
            if sys.platform == "win32":
                os.startfile(pasta)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", pasta])
            else:
                subprocess.Popen(["xdg-open", pasta])
        except Exception as e:
            self.lbl_status.setText(f"❌ Erro ao gerar: {str(e)}")
            self.lbl_status.setStyleSheet("color: #ff6b6b; font-size: 13px;")


# ─────────────────────────────────────────────────────────────────────────────
# Página principal do Caixa (QTabWidget)
# ─────────────────────────────────────────────────────────────────────────────
class CaixaPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(0)

        titulo = QLabel("💰  Caixa")
        titulo.setObjectName("titulo_pagina")
        titulo.setContentsMargins(8, 4, 0, 8)
        layout.addWidget(titulo)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)

        self.aba_lancamentos = AbaLancamentos()
        self.aba_maquinas    = MaquinaPage()
        self.aba_relatorio   = AbaRelatorio()

        self.tabs.addTab(self.aba_lancamentos, "📋  Lançamentos")
        self.tabs.addTab(self.aba_maquinas,    "🖥️  Máquinas e Bandeiras")
        self.tabs.addTab(self.aba_relatorio,   "📊  Relatório Excel")

        layout.addWidget(self.tabs)
        self.setLayout(layout)

    def carregar_dados(self):
        self.aba_lancamentos.carregar_dados()
