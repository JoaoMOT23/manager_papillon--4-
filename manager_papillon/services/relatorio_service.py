import os
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter

from services.caixa_service import listar_transacoes, resumo_caixa


# ── Paleta de cores ───────────────────────────────────────────────────────────
COR_HEADER      = "B88A56"   # marrom padrão do tema
COR_SUBHEADER   = "3D3D3D"   # cinza escuro
COR_ENTRADA     = "D4EDDA"   # verde claro
COR_SAIDA       = "F8D7DA"   # vermelho claro
COR_TOTAL       = "FFF3CD"   # amarelo suave
COR_BRANCO      = "FFFFFF"
COR_CINZA_CLARO = "F5F5F5"


def _borda_fina():
    lado = Side(style="thin", color="CCCCCC")
    return Border(left=lado, right=lado, top=lado, bottom=lado)


def _celula(ws, linha, col, valor, negrito=False, cor_fundo=None,
            alinhamento="left", formato=None, cor_fonte="000000"):
    cell = ws.cell(row=linha, column=col, value=valor)
    cell.font = Font(
        bold=negrito,
        color=cor_fonte,
        name="Arial",
        size=10,
    )
    cell.alignment = Alignment(horizontal=alinhamento, vertical="center")
    cell.border = _borda_fina()
    if cor_fundo:
        cell.fill = PatternFill("solid", start_color=cor_fundo)
    if formato:
        cell.number_format = formato
    return cell


def gerar_relatorio_excel(periodo: str, data_inicio: str = None, data_fim: str = None) -> str:
    """
    periodo: 'dia' ou 'mes'
    data_inicio / data_fim: strings 'YYYY-MM-DD'
    Retorna o caminho do arquivo gerado.
    """

    transacoes = listar_transacoes(data_inicio, data_fim)
    resumo     = resumo_caixa(data_inicio, data_fim)

    wb = Workbook()

    # ── Aba 1: Lançamentos ────────────────────────────────────────────────────
    ws1 = wb.active
    ws1.title = "Lançamentos"

    # Título
    ws1.merge_cells("A1:G1")
    titulo_cell = ws1["A1"]
    if periodo == "dia":
        titulo_txt = f"Relatório do Dia — {data_inicio or datetime.today().strftime('%Y-%m-%d')}"
    else:
        titulo_txt = f"Relatório do Mês — {data_inicio or ''} a {data_fim or ''}"
    titulo_cell.value = titulo_txt
    titulo_cell.font  = Font(bold=True, size=14, color=COR_BRANCO, name="Arial")
    titulo_cell.fill  = PatternFill("solid", start_color=COR_HEADER)
    titulo_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[1].height = 30

    # Geração
    ws1.merge_cells("A2:G2")
    gen_cell = ws1["A2"]
    gen_cell.value = f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    gen_cell.font  = Font(italic=True, size=9, color="666666", name="Arial")
    gen_cell.alignment = Alignment(horizontal="right")

    # Cabeçalhos da tabela
    headers = ["ID", "Data/Hora", "Descrição", "Pagamento", "Tipo", "Valor (R$)", "OS"]
    for col, h in enumerate(headers, start=1):
        _celula(ws1, 3, col, h, negrito=True,
                cor_fundo=COR_SUBHEADER, alinhamento="center", cor_fonte=COR_BRANCO)

    ws1.row_dimensions[3].height = 20

    # Dados
    for i, t in enumerate(transacoes):
        tid, data_hora, descricao, valor, tipo_pag, tipo_op, os_id = t
        linha = 4 + i
        cor_linha = COR_ENTRADA if tipo_op == "Entrada" else COR_SAIDA
        if i % 2 == 0:
            # alterna levemente entre a cor do tipo e branco
            pass

        _celula(ws1, linha, 1, tid,         alinhamento="center", cor_fundo=cor_linha)
        _celula(ws1, linha, 2, data_hora,   alinhamento="center", cor_fundo=cor_linha)
        _celula(ws1, linha, 3, descricao,   cor_fundo=cor_linha)
        _celula(ws1, linha, 4, tipo_pag,    alinhamento="center", cor_fundo=cor_linha)
        _celula(ws1, linha, 5, tipo_op,     alinhamento="center", cor_fundo=cor_linha)
        _celula(ws1, linha, 6, valor,       alinhamento="right",
                cor_fundo=cor_linha, formato='"R$"#,##0.00')
        _celula(ws1, linha, 7, os_id or "", alinhamento="center", cor_fundo=cor_linha)

    # Linha de total
    total_linha = 4 + len(transacoes)
    ws1.merge_cells(f"A{total_linha}:E{total_linha}")
    _celula(ws1, total_linha, 1, "SALDO DO PERÍODO",
            negrito=True, cor_fundo=COR_TOTAL, alinhamento="right")
    _celula(ws1, total_linha, 6, resumo["saldo"],
            negrito=True, cor_fundo=COR_TOTAL, alinhamento="right",
            formato='"R$"#,##0.00')

    # Larguras
    larguras = [6, 18, 40, 14, 10, 14, 8]
    for i, w in enumerate(larguras, start=1):
        ws1.column_dimensions[get_column_letter(i)].width = w

    # ── Aba 2: Resumo ─────────────────────────────────────────────────────────
    ws2 = wb.create_sheet("Resumo")

    ws2.merge_cells("A1:C1")
    r1 = ws2["A1"]
    r1.value = "Resumo por Forma de Pagamento"
    r1.font  = Font(bold=True, size=13, color=COR_BRANCO, name="Arial")
    r1.fill  = PatternFill("solid", start_color=COR_HEADER)
    r1.alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[1].height = 28

    _celula(ws2, 2, 1, "Forma",   negrito=True, cor_fundo=COR_SUBHEADER,
            alinhamento="center", cor_fonte=COR_BRANCO)
    _celula(ws2, 2, 2, "Entradas (R$)", negrito=True, cor_fundo=COR_SUBHEADER,
            alinhamento="center", cor_fonte=COR_BRANCO)

    linhas_resumo = [
        ("💵  Dinheiro",       resumo["dinheiro"]),
        ("💳  Cartão",         resumo["cartao"]),
        ("⚡  Pix",            resumo["pix"]),
    ]

    for i, (label, valor) in enumerate(linhas_resumo):
        linha = 3 + i
        cor = COR_CINZA_CLARO if i % 2 == 0 else COR_BRANCO
        _celula(ws2, linha, 1, label,  cor_fundo=cor)
        _celula(ws2, linha, 2, valor,  cor_fundo=cor,
                alinhamento="right", formato='"R$"#,##0.00')

    # Separador saídas
    sep = 3 + len(linhas_resumo)
    _celula(ws2, sep, 1, "📤  Total Saídas",
            negrito=True, cor_fundo="FCE4E4")
    _celula(ws2, sep, 2, resumo["total_saida"],
            negrito=True, cor_fundo="FCE4E4",
            alinhamento="right", formato='"R$"#,##0.00')

    # Total entradas
    _celula(ws2, sep + 1, 1, "📥  Total Entradas",
            negrito=True, cor_fundo="E8F5E9")
    _celula(ws2, sep + 1, 2, resumo["total_entrada"],
            negrito=True, cor_fundo="E8F5E9",
            alinhamento="right", formato='"R$"#,##0.00')

    # Saldo final
    _celula(ws2, sep + 2, 1, "🏦  Saldo Final",
            negrito=True, cor_fundo=COR_TOTAL)
    _celula(ws2, sep + 2, 2, resumo["saldo"],
            negrito=True, cor_fundo=COR_TOTAL,
            alinhamento="right", formato='"R$"#,##0.00')

    ws2.column_dimensions["A"].width = 24
    ws2.column_dimensions["B"].width = 18

    # ── Salva arquivo ─────────────────────────────────────────────────────────
    pasta = os.path.join(os.path.expanduser("~"), "Relatórios Caixa")
    os.makedirs(pasta, exist_ok=True)

    agora = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome  = f"relatorio_caixa_{periodo}_{agora}.xlsx"
    caminho = os.path.join(pasta, nome)

    wb.save(caminho)
    return caminho
