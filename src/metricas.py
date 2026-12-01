"""
Cálculos do dashboard (só pandas, sem nada de tela).

Separar os cálculos da parte visual é uma boa prática:
- o app.py fica curto e fácil de ler;
- dá para testar os números sem abrir o dashboard;
- se um dia o painel for para o Power BI ou para outra ferramenta, a lógica continua aqui.
"""

from pathlib import Path

import numpy as np
import pandas as pd

DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
FAIXAS_RESPOSTA = [0, 5, 15, 30, 60, 180, np.inf]
ROTULOS_RESPOSTA = ["até 5 min", "5 a 15 min", "15 a 30 min", "30 min a 1 h", "1 a 3 h", "mais de 3 h"]
RESPOSTA_RAPIDA_MIN = 15  # meta: responder em até 15 minutos


# ---------------------------------------------------------------------------
# Carregar e preparar
# ---------------------------------------------------------------------------
def carregar_dados(pasta: Path) -> dict[str, pd.DataFrame]:
    produtos = pd.read_csv(pasta / "produtos.csv")
    pedidos = pd.read_csv(pasta / "pedidos.csv", parse_dates=["data_hora"])
    itens = pd.read_csv(pasta / "itens_pedido.csv")
    atendimentos = pd.read_csv(pasta / "atendimentos.csv", parse_dates=["data_hora"])
    avaliacoes = pd.read_csv(pasta / "avaliacoes.csv", parse_dates=["data"])

    # Custo e faturamento de cada item
    itens = itens.merge(produtos[["produto", "categoria", "custo"]], on="produto", how="left")
    itens["faturamento"] = itens["quantidade"] * itens["preco_unitario"]
    itens["custo_total"] = itens["quantidade"] * itens["custo"]

    # Quanto sobra de cada pedido depois das taxas e do custo dos produtos
    custo_pedido = itens.groupby("id_pedido")["custo_total"].sum()
    pedidos["custo_produtos"] = pedidos["id_pedido"].map(custo_pedido).fillna(0)
    pedidos["taxas"] = pedidos["taxa_plataforma"] + pedidos["taxa_pagamento"]
    pedidos["lucro_bruto"] = pedidos["valor_bruto"] - pedidos["taxas"] - pedidos["custo_produtos"]
    pedidos["data"] = pedidos["data_hora"].dt.normalize()
    pedidos["mes"] = pedidos["data_hora"].dt.to_period("M").dt.to_timestamp()
    pedidos["dia_semana"] = pedidos["data_hora"].dt.dayofweek
    pedidos["hora"] = pedidos["data_hora"].dt.hour

    itens = itens.merge(pedidos[["id_pedido", "data", "canal"]], on="id_pedido", how="inner")

    atendimentos["faixa_resposta"] = pd.cut(
        atendimentos["tempo_resposta_min"], FAIXAS_RESPOSTA, labels=ROTULOS_RESPOSTA, right=True
    )
    atendimentos["hora"] = atendimentos["data_hora"].dt.hour
    atendimentos["data"] = atendimentos["data_hora"].dt.normalize()

    avaliacoes = avaliacoes.merge(pedidos[["id_pedido", "canal"]], on="id_pedido", how="left")
    avaliacoes["mes"] = avaliacoes["data"].dt.to_period("M").dt.to_timestamp()

    return {"produtos": produtos, "pedidos": pedidos, "itens": itens,
            "atendimentos": atendimentos, "avaliacoes": avaliacoes}


def filtrar(dados: dict, inicio, fim, canais: list[str]) -> dict[str, pd.DataFrame]:
    """Aplica o período e os canais escolhidos na barra lateral."""
    inicio, fim = pd.Timestamp(inicio), pd.Timestamp(fim)

    def no_periodo(df, coluna="data"):
        return df[(df[coluna] >= inicio) & (df[coluna] <= fim)]

    pedidos = no_periodo(dados["pedidos"])
    pedidos = pedidos[pedidos["canal"].isin(canais)]
    itens = dados["itens"][dados["itens"]["id_pedido"].isin(pedidos["id_pedido"])]
    atendimentos = no_periodo(dados["atendimentos"])
    atendimentos = atendimentos[atendimentos["canal"].isin(canais)]
    avaliacoes = no_periodo(dados["avaliacoes"])
    avaliacoes = avaliacoes[avaliacoes["canal"].isin(canais)]
    return {"pedidos": pedidos, "itens": itens, "atendimentos": atendimentos,
            "avaliacoes": avaliacoes}


# ---------------------------------------------------------------------------
# Indicadores do topo
# ---------------------------------------------------------------------------
def indicadores(f: dict) -> dict:
    p, a, r = f["pedidos"], f["atendimentos"], f["avaliacoes"]
    faturamento = p["valor_bruto"].sum()
    return {
        "faturamento": faturamento,
        "pedidos": len(p),
        "ticket_medio": faturamento / len(p) if len(p) else 0,
        "lucro_bruto": p["lucro_bruto"].sum(),
        "margem": p["lucro_bruto"].sum() / faturamento if faturamento else 0,
        "conversao": a["virou_pedido"].mean() if len(a) else np.nan,
        "nota_media": r["nota"].mean() if len(r) else np.nan,
        "n_avaliacoes": len(r),
    }


# ---------------------------------------------------------------------------
# Aba Vendas
# ---------------------------------------------------------------------------
def faturamento_mensal(p: pd.DataFrame) -> pd.DataFrame:
    return (p.groupby(["mes", "canal"], as_index=False)
             .agg(faturamento=("valor_bruto", "sum"), pedidos=("id_pedido", "size")))


def mapa_de_calor(p: pd.DataFrame) -> pd.DataFrame:
    """Média de pedidos por dia da semana x hora (quando a cozinha mais trabalha)."""
    n_dias = p.groupby("dia_semana")["data"].nunique()
    tabela = p.pivot_table(index="dia_semana", columns="hora", values="id_pedido",
                           aggfunc="size", fill_value=0)
    tabela = tabela.div(n_dias.reindex(tabela.index), axis=0)
    tabela = tabela.reindex(index=range(7), columns=range(8, 23), fill_value=0)
    tabela.index = DIAS
    return tabela


def ranking_produtos(itens: pd.DataFrame) -> pd.DataFrame:
    r = (itens.groupby(["produto", "categoria"], as_index=False)
              .agg(quantidade=("quantidade", "sum"), faturamento=("faturamento", "sum"),
                   custo=("custo_total", "sum")))
    r["margem_produto"] = (r["faturamento"] - r["custo"]) / r["faturamento"]
    r["participacao"] = r["faturamento"] / r["faturamento"].sum()
    return r.sort_values("faturamento", ascending=False)


# ---------------------------------------------------------------------------
# Aba Canais
# ---------------------------------------------------------------------------
def comparativo_canais(p: pd.DataFrame) -> pd.DataFrame:
    c = (p.groupby("canal", as_index=False)
          .agg(pedidos=("id_pedido", "size"), faturamento=("valor_bruto", "sum"),
               taxas=("taxas", "sum"), custo_produtos=("custo_produtos", "sum"),
               lucro_bruto=("lucro_bruto", "sum")))
    c["ticket_medio"] = c["faturamento"] / c["pedidos"]
    c["sobra_a_cada_100"] = 100 * c["lucro_bruto"] / c["faturamento"]
    c["participacao_pedidos"] = c["pedidos"] / c["pedidos"].sum()
    c["participacao_lucro"] = c["lucro_bruto"] / c["lucro_bruto"].sum()
    return c.sort_values("faturamento", ascending=False)


def recompra_por_canal(p: pd.DataFrame) -> pd.DataFrame:
    """% de clientes que voltaram a comprar, pelo canal do 1º pedido."""
    primeiro = p.sort_values("data_hora").groupby("id_cliente").agg(
        canal=("canal", "first"), n_pedidos=("id_pedido", "size"))
    r = primeiro.groupby("canal", as_index=False).agg(
        clientes=("n_pedidos", "size"), voltaram=("n_pedidos", lambda s: (s >= 2).sum()))
    r["taxa_recompra"] = r["voltaram"] / r["clientes"]
    return r


# ---------------------------------------------------------------------------
# Aba Atendimento
# ---------------------------------------------------------------------------
def conversao_por_tempo(a: pd.DataFrame) -> pd.DataFrame:
    return (a.groupby("faixa_resposta", observed=False, as_index=False)
             .agg(conversas=("id_atendimento", "size"), viraram_pedido=("virou_pedido", "sum"))
             .assign(conversao=lambda d: d["viraram_pedido"] / d["conversas"].replace(0, np.nan)))


def resposta_por_hora(a: pd.DataFrame) -> pd.DataFrame:
    return (a.groupby("hora", as_index=False)
             .agg(mediana_min=("tempo_resposta_min", "median"), conversas=("id_atendimento", "size")))


def vendas_perdidas(a: pd.DataFrame, p: pd.DataFrame, limite_lento: int = 60) -> dict:
    """Estimativa simples e explicável do dinheiro que ficou na mesa.

    Pergunta: se as conversas que hoje esperam mais de 1 hora tivessem a mesma
    taxa de conversão das conversas respondidas em até 15 minutos, quantos
    pedidos a mais teriam saído? Multiplicamos esses pedidos pelo ticket médio
    do WhatsApp/Instagram.
    """
    vazio = {"conversas_lentas": 0, "pct_lentas": np.nan, "conv_rapida": np.nan,
             "conv_lenta": np.nan, "pedidos_perdidos": 0.0, "receita_perdida": 0.0}
    if a.empty:
        return vazio
    rapida = a[a["tempo_resposta_min"] <= RESPOSTA_RAPIDA_MIN]
    lenta = a[a["tempo_resposta_min"] > limite_lento]
    if rapida.empty or lenta.empty:
        return vazio | {"conversas_lentas": len(lenta), "pct_lentas": len(lenta) / len(a)}
    conv_rapida = rapida["virou_pedido"].mean()
    conv_lenta = lenta["virou_pedido"].mean()
    perdidos = max(0.0, len(lenta) * (conv_rapida - conv_lenta))
    diretos = p[p["canal"].isin(["WhatsApp", "Instagram"])]
    ticket = diretos["valor_bruto"].mean() if len(diretos) else 0.0
    return {"conversas_lentas": len(lenta), "pct_lentas": len(lenta) / len(a),
            "conv_rapida": conv_rapida, "conv_lenta": conv_lenta,
            "pedidos_perdidos": perdidos, "receita_perdida": perdidos * ticket}


def conversas_noturnas(a: pd.DataFrame, hora_corte: int = 19) -> dict:
    """Mensagens que chegam depois do expediente: quantas são e quantas viram pedido."""
    if a.empty:
        return {"pct_noite": np.nan, "conv_noite": np.nan, "conv_dia": np.nan,
                "mediana_noite_h": np.nan}
    noite = a[a["hora"] >= hora_corte]
    dia = a[a["hora"] < hora_corte]
    return {"pct_noite": len(noite) / len(a),
            "conv_noite": noite["virou_pedido"].mean() if len(noite) else np.nan,
            "conv_dia": dia["virou_pedido"].mean() if len(dia) else np.nan,
            "mediana_noite_h": noite["tempo_resposta_min"].median() / 60 if len(noite) else np.nan}


# ---------------------------------------------------------------------------
# Aba Reputação
# ---------------------------------------------------------------------------
def nota_mensal(r: pd.DataFrame) -> pd.DataFrame:
    return (r.groupby("mes", as_index=False)
             .agg(nota_media=("nota", "mean"), avaliacoes=("nota", "size")))


def motivos_negativos(r: pd.DataFrame) -> pd.DataFrame:
    neg = r[r["nota"] <= 3]
    m = neg["motivo_principal"].value_counts().rename_axis("motivo").reset_index(name="avaliacoes")
    m["participacao"] = m["avaliacoes"] / m["avaliacoes"].sum() if len(m) else 0
    return m


def nota_por_atraso(r: pd.DataFrame, p: pd.DataFrame) -> pd.DataFrame:
    base = r.merge(p[["id_pedido", "atraso_entrega_min"]], on="id_pedido", how="inner")
    base["faixa_atraso"] = pd.cut(base["atraso_entrega_min"], [-1, 0, 15, 30, np.inf],
                                  labels=["No horário", "até 15 min", "15 a 30 min", "mais de 30 min"])
    return (base.groupby("faixa_atraso", observed=False, as_index=False)
                .agg(nota_media=("nota", "mean"), avaliacoes=("nota", "size")))


# ---------------------------------------------------------------------------
# Formatação em português
# ---------------------------------------------------------------------------
def reais(valor: float, casas: int = 0) -> str:
    texto = f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def numero(valor: float, casas: int = 0) -> str:
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(valor: float, casas: int = 0) -> str:
    return f"{numero(100 * valor, casas)}%"


# ---------------------------------------------------------------------------
# Série mensal (minigráficos e variação dos indicadores do topo)
# ---------------------------------------------------------------------------
def serie_mensal(f: dict) -> pd.DataFrame:
    p, a, r = f["pedidos"], f["atendimentos"], f["avaliacoes"]
    s = p.groupby("mes").agg(faturamento=("valor_bruto", "sum"), pedidos=("id_pedido", "size"),
                             lucro_bruto=("lucro_bruto", "sum"))
    s["ticket_medio"] = s["faturamento"] / s["pedidos"]
    if len(a):
        a = a.assign(mes=a["data"].dt.to_period("M").dt.to_timestamp())
        s["conversao"] = a.groupby("mes")["virou_pedido"].mean()
    else:
        s["conversao"] = np.nan
    s["nota_media"] = r.groupby("mes")["nota"].mean() if len(r) else np.nan
    return s.sort_index()


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def nome_mes(ts) -> str:
    return f"{MESES[ts.month - 1]}/{str(ts.year)[2:]}"
