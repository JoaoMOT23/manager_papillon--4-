import math


def texto_para_float(valor, padrao=0):

    try:
        return float(
            str(valor).strip().replace(",", ".")
        )

    except:
        return padrao


def formatar_moeda(valor):

    return f"R$ {valor:.2f}".replace(".", ",")


def arredondar_para_050(valor):

    return math.ceil(valor * 2) / 2


def calcular_area_m2(largura_cm, altura_cm):

    largura_m = largura_cm / 100

    altura_m = altura_cm / 100

    return largura_m * altura_m


def calcular_moldura_ml(
    largura_cm,
    altura_cm,
    perda_ml=0.24
):

    largura_m = largura_cm / 100

    altura_m = altura_cm / 100

    perimetro = (
        (largura_m * 2)
        +
        (altura_m * 2)
    )

    return perimetro + perda_ml


def gerar_itens_automaticos(
    largura_cm,
    altura_cm,
    quantidade
):

    area = (
        calcular_area_m2(
            largura_cm,
            altura_cm
        )
        *
        quantidade
    )

    moldura_ml = (
        calcular_moldura_ml(
            largura_cm,
            altura_cm
        )
        *
        quantidade
    )

    itens = [

        {
            "codigo": "EUCATEX",

            "produto": "Fundo Eucatex",

            "qtd": area,

            "un": "M²",

            "unitario": 70.00
        },

        {
            "codigo": "VIDRO",

            "produto": "Vidro normal",

            "qtd": area,

            "un": "M²",

            "unitario": 95.00
        },

        {
            "codigo": "MOLD 045 1011",

            "produto": "Moldura Preta Lisa",

            "qtd": moldura_ml,

            "un": "ML",

            "unitario": 42.24
        }
    ]

    for item in itens:

        item["total"] = (
            item["qtd"]
            *
            item["unitario"]
        )

    return itens