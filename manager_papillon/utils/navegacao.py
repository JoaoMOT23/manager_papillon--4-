def configurar_enter(campo_atual, proximo_campo):
    campo_atual.returnPressed.connect(proximo_campo.setFocus)
