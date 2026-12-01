"""
Gera a base de dados FICTÍCIA da Doce Lume Confeitaria (negócio inventado).

Por que gerar os dados em vez de baixar?
- Nenhum dado real de cliente é usado (privacidade e LGPD).
- Conseguimos colocar padrões que existem em negócios de verdade
  (fim de semana mais cheio, datas comemorativas, cliente que desiste
  quando a resposta demora) e depois mostrar que o dashboard encontra esses padrões.

Como rodar (dentro da pasta do projeto):
    python src/gerar_dados.py

Saída: 5 arquivos CSV na pasta dados/.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEMENTE = 42  # fixa o sorteio: rodando de novo, os dados saem iguais
rng = np.random.default_rng(SEMENTE)

PASTA_DADOS = Path(__file__).resolve().parent.parent / "dados"
INICIO = pd.Timestamp("2025-12-01")
FIM = pd.Timestamp("2026-11-30")

# ---------------------------------------------------------------------------
# 1. Cardápio
# ---------------------------------------------------------------------------
# meses_venda = em quais meses o produto existe (None = o ano todo)
PRODUTOS = [
    # produto,                          categoria,     preço,  custo, meses_venda
    ("Bolo de Cenoura com Chocolate",   "Bolos",        75.0,  27.0, None),
    ("Bolo Red Velvet",                 "Bolos",       110.0,  41.0, None),
    ("Bolo de Prestígio",               "Bolos",        95.0,  35.0, None),
    ("Torta de Limão",                  "Tortas",       85.0,  30.0, None),
    ("Torta Holandesa",                 "Tortas",       98.0,  37.0, None),
    ("Cento de Brigadeiro Gourmet",     "Docinhos",    180.0,  66.0, None),
    ("Caixa com 12 Brigadeiros",        "Docinhos",     48.0,  16.0, None),
    ("Bolo de Pote",                    "Individuais",  16.0,   5.5, None),
    ("Brownie",                         "Individuais",  12.0,   3.8, None),
    ("Cookie Recheado",                 "Individuais",  10.0,   3.1, None),
    ("Ovo de Páscoa Trufado",           "Sazonais",     89.0,  33.0, [3, 4]),
    ("Kit Dia das Mães",                "Sazonais",    120.0,  43.0, [5]),
    ("Cesta Dia dos Namorados",         "Sazonais",    135.0,  49.0, [6]),
    ("Panetone Artesanal",              "Sazonais",     79.0,  27.0, [11, 12]),
]
produtos = pd.DataFrame(
    PRODUTOS, columns=["produto", "categoria", "preco", "custo", "meses_venda"]
)

# ---------------------------------------------------------------------------
# 2. Regras do negócio (os "padrões escondidos" nos dados)
# ---------------------------------------------------------------------------
PEDIDOS_BASE_DIA = 12
PESO_DIA_SEMANA = {0: 0.60, 1: 0.75, 2: 0.85, 3: 0.95, 4: 1.20, 5: 1.55, 6: 1.25}

# Datas comemorativas: (data, dias antes que começa o pico, multiplicador)
PICOS = [
    (pd.Timestamp("2025-12-24"), 10, 1.9),  # Natal
    (pd.Timestamp("2026-04-05"), 12, 1.7),  # Páscoa
    (pd.Timestamp("2026-05-10"), 6, 2.0),   # Dia das Mães
    (pd.Timestamp("2026-06-12"), 4, 1.8),   # Dia dos Namorados
]

# Peso de cada hora do dia em que a mensagem / o pedido chega
HORAS = np.arange(8, 23)
PESO_HORA_DIRETO = np.array([3, 7, 10, 10, 6, 6, 8, 9, 9, 8, 7, 6, 5, 3, 2], float)
PESO_HORA_IFOOD = np.array([1, 2, 3, 5, 6, 6, 8, 10, 10, 8, 9, 11, 10, 7, 4], float)

# O que cada canal costuma vender (encomenda grande x vontade de doce na hora)
PESO_CATEGORIA = {
    "WhatsApp":  {"Bolos": 9, "Tortas": 5, "Docinhos": 7, "Individuais": 3, "Sazonais": 9},
    "Instagram": {"Bolos": 7, "Tortas": 4, "Docinhos": 6, "Individuais": 4, "Sazonais": 8},
    "iFood":     {"Bolos": 2, "Tortas": 2, "Docinhos": 2, "Individuais": 12, "Sazonais": 3},
}

TAXA_IFOOD = 0.23          # comissão do plano com entrega do iFood (estimativa)
TAXA_CARTAO = 0.032        # taxa média da maquininha / pagamento online
BAIRROS = ["Savassi", "Funcionários", "Lourdes", "Sion", "Anchieta", "Serra",
           "Santo Agostinho", "Cidade Nova", "Buritis", "Pampulha", "Castelo", "Centro"]
PESO_BAIRROS = np.array([12, 11, 9, 9, 7, 8, 7, 6, 8, 6, 5, 4], float)


def multiplicador_do_dia(dia: pd.Timestamp) -> float:
    m = PESO_DIA_SEMANA[dia.dayofweek]
    m *= 1 + 0.012 * ((dia - INICIO).days / 30)   # negócio crescendo ~1% ao mês
    if dia.month in (1, 2):                       # férias: mais fraco
        m *= 0.85
    for data_pico, dias_antes, mult in PICOS:
        if 0 <= (data_pico - dia).days <= dias_antes:
            m *= mult
    return m


def tempo_de_resposta(dia: pd.Timestamp, hora: int, movimento: float) -> float:
    """Minutos até a confeitaria responder a mensagem.

    A dona atende sozinha: quando a cozinha está cheia (sábado, véspera de
    data comemorativa) ou a mensagem chega à noite, a resposta demora.
    """
    if hora >= 19:                                     # depois do expediente
        if rng.random() < 0.55:
            return float((24 - hora + 8) * 60 + rng.integers(0, 90))  # só na manhã seguinte
        mediana = 70
    elif hora in (10, 11) or (14 <= hora <= 16):       # horários de produção
        mediana = 22
    else:
        mediana = 9
    mediana *= movimento ** 1.3                         # dia cheio = resposta mais lenta
    return float(np.clip(rng.lognormal(np.log(mediana), 0.75), 1, 1500))


def chance_de_virar_pedido(minutos: float) -> float:
    """Quanto mais demora a resposta, mais o cliente desiste (compra em outro lugar)."""
    return 0.13 + 0.60 * np.exp(-minutos / 40)


def sortear_itens(canal: str, mes: int) -> list[tuple[str, int]]:
    disponiveis = produtos[produtos["meses_venda"].apply(lambda m: m is None or mes in m)]
    pesos = disponiveis["categoria"].map(PESO_CATEGORIA[canal]).astype(float).to_numpy().copy()
    sazonal = (disponiveis["categoria"] == "Sazonais").to_numpy()
    pesos[sazonal] *= 3                       # no mês certo, o sazonal é o campeão
    pesos /= pesos.sum()

    n_itens = rng.choice([1, 2, 3], p=[0.62, 0.28, 0.10])
    escolhidos = rng.choice(disponiveis["produto"].to_numpy(), size=n_itens, replace=False, p=pesos)
    itens = []
    for p in escolhidos:
        cat = produtos.loc[produtos["produto"] == p, "categoria"].iloc[0]
        qtd = int(rng.choice([1, 2, 3, 4], p=[0.4, 0.35, 0.15, 0.1])) if cat == "Individuais" else 1
        itens.append((p, qtd))
    return itens


def main() -> None:
    PASTA_DADOS.mkdir(exist_ok=True)
    preco = produtos.set_index("produto")["preco"].to_dict()

    atendimentos, pedidos, itens = [], [], []
    clientes_existentes: list[int] = []
    bairro_do_cliente: dict[int, str] = {}  # cada cliente mora em um bairro só
    proximo_cliente = 1
    id_pedido = 1
    id_atend = 1

    clientes_diretos: list[int] = []   # conhecem a loja pelo WhatsApp/Instagram
    clientes_ifood: list[int] = []     # chegaram pelo app

    def escolher_cliente(canal: str) -> int:
        nonlocal proximo_cliente
        # Quem fala direto com a loja cria vínculo e volta mais.
        # No iFood o cliente é "do app": compara lojas e troca com facilidade.
        lista = clientes_ifood if canal == "iFood" else clientes_diretos
        chance_voltar = 0.20 if canal == "iFood" else 0.46
        if lista and rng.random() < chance_voltar:
            return int(rng.choice(lista))
        novo = proximo_cliente
        proximo_cliente += 1
        clientes_existentes.append(novo)
        lista.append(novo)
        bairro_do_cliente[novo] = str(rng.choice(BAIRROS, p=PESO_BAIRROS / PESO_BAIRROS.sum()))
        return novo

    def registrar_pedido(momento, canal, cliente, tempo_resp):
        nonlocal id_pedido
        lista = sortear_itens(canal, momento.month)
        valor = sum(preco[p] * q for p, q in lista)
        pagamento = "iFood (online)" if canal == "iFood" else rng.choice(["Pix", "Cartão"], p=[0.68, 0.32])
        taxa_plat = round(valor * TAXA_IFOOD, 2) if canal == "iFood" else 0.0
        taxa_pag = round(valor * TAXA_CARTAO, 2) if pagamento != "Pix" else 0.0
        movimento = multiplicador_do_dia(momento.normalize())
        atraso = max(0.0, rng.normal(-5 + 14 * (movimento - 1), 12))
        pedidos.append({
            "id_pedido": id_pedido, "data_hora": momento, "canal": canal,
            "id_cliente": cliente, "bairro": bairro_do_cliente[cliente],
            "forma_pagamento": pagamento, "valor_bruto": round(valor, 2),
            "taxa_plataforma": taxa_plat, "taxa_pagamento": taxa_pag,
            "tempo_resposta_min": tempo_resp, "atraso_entrega_min": round(atraso),
        })
        for p, q in lista:
            itens.append({"id_pedido": id_pedido, "produto": p, "quantidade": q,
                          "preco_unitario": preco[p]})
        id_pedido += 1
        return id_pedido - 1

    for dia in pd.date_range(INICIO, FIM, freq="D"):
        movimento = multiplicador_do_dia(dia)

        # --- Conversas no WhatsApp e no Instagram (viram pedido ou não) ---
        n_conversas = rng.poisson(PEDIDOS_BASE_DIA * 0.68 * movimento / 0.40)
        for _ in range(n_conversas):
            canal = rng.choice(["WhatsApp", "Instagram"], p=[0.72, 0.28])
            hora = int(rng.choice(HORAS, p=PESO_HORA_DIRETO / PESO_HORA_DIRETO.sum()))
            momento = dia + pd.Timedelta(hours=hora, minutes=int(rng.integers(0, 60)))
            espera = round(tempo_de_resposta(dia, hora, movimento), 1)
            virou = rng.random() < chance_de_virar_pedido(espera)
            pid = None
            if virou:
                cliente = escolher_cliente(canal)
                pid = registrar_pedido(momento + pd.Timedelta(minutes=espera), canal, cliente, espera)
            atendimentos.append({"id_atendimento": id_atend, "data_hora": momento, "canal": canal,
                                 "tempo_resposta_min": espera, "virou_pedido": virou, "id_pedido": pid})
            id_atend += 1

        # --- Pedidos do iFood (entram direto, sem conversa) ---
        for _ in range(rng.poisson(PEDIDOS_BASE_DIA * 0.42 * movimento)):
            hora = int(rng.choice(HORAS, p=PESO_HORA_IFOOD / PESO_HORA_IFOOD.sum()))
            momento = dia + pd.Timedelta(hours=hora, minutes=int(rng.integers(0, 60)))
            registrar_pedido(momento, "iFood", escolher_cliente("iFood"), None)

    df_pedidos = pd.DataFrame(pedidos)
    df_pedidos["data_hora"] = df_pedidos["data_hora"].dt.floor("min")
    # Conversa da noite de 30/11 que só virou pedido em dezembro fica fora do período
    df_pedidos = df_pedidos[df_pedidos["data_hora"] < FIM + pd.Timedelta(days=1)]
    df_atend = pd.DataFrame(atendimentos)
    fora = ~df_atend["id_pedido"].isin(df_pedidos["id_pedido"])
    df_atend.loc[fora, ["virou_pedido", "id_pedido"]] = [False, None]
    df_atend["id_pedido"] = df_atend["id_pedido"].astype("Int64")

    # --- Avaliações no Google: nota cai com atraso e com demora na resposta ---
    avaliacoes = []
    for p in df_pedidos.itertuples():
        if rng.random() > 0.09:          # só ~9% dos clientes avaliam
            continue
        nota = 4.75
        nota -= 0.035 * max(0, p.atraso_entrega_min - 10)
        if p.tempo_resposta_min and p.tempo_resposta_min > 60:
            nota -= 0.9
        nota = int(np.clip(round(nota + rng.normal(0, 0.7)), 1, 5))
        if nota <= 3:
            motivos = ["Atraso na entrega", "Demora para responder", "Produto chegou danificado",
                       "Sabor abaixo do esperado", "Preço alto"]
            pesos = np.array([4 if p.atraso_entrega_min > 20 else 1,
                              4 if (p.tempo_resposta_min or 0) > 60 else 0.5, 1, 1, 1], float)
        else:
            motivos = ["Sabor", "Atendimento", "Apresentação do produto", "Entrega rápida"]
            pesos = np.array([5, 3, 2, 2], float)
        avaliacoes.append({
            "data": (p.data_hora + pd.Timedelta(days=int(rng.integers(0, 3)))).date(),
            "id_pedido": p.id_pedido, "nota": nota,
            "motivo_principal": rng.choice(motivos, p=pesos / pesos.sum()),
            "respondida_pela_loja": bool(rng.random() < (0.30 if nota >= 4 else 0.22)),
        })

    produtos.drop(columns="meses_venda").to_csv(PASTA_DADOS / "produtos.csv", index=False)
    df_pedidos.to_csv(PASTA_DADOS / "pedidos.csv", index=False)
    pd.DataFrame(itens).query("id_pedido in @df_pedidos.id_pedido").to_csv(
        PASTA_DADOS / "itens_pedido.csv", index=False)
    df_atend.to_csv(PASTA_DADOS / "atendimentos.csv", index=False)
    pd.DataFrame(avaliacoes).to_csv(PASTA_DADOS / "avaliacoes.csv", index=False)

    print(f"Pedidos: {len(df_pedidos):,} | Conversas: {len(atendimentos):,} | "
          f"Avaliações: {len(avaliacoes):,}")
    print(f"Arquivos salvos em: {PASTA_DADOS}")


if __name__ == "__main__":
    main()
