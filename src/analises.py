"""
Análises avançadas do dashboard:

1. Previsão de pedidos (dezembro/2026 e janeiro/2027)
2. Segmentação de clientes (RFM)

As duas foram feitas "na mão", com pandas e numpy, para que cada passo
possa ser explicado para quem contrata: nada de caixa-preta.
"""

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# 1. PREVISÃO DE PEDIDOS
# ---------------------------------------------------------------------------
# Ideia: pedidos do dia = tendência × efeito do dia da semana × efeito do mês
#                         × efeito da data comemorativa
# Cada efeito é aprendido com o histórico de 12 meses.

DATAS_COMEMORATIVAS = {
    # nome: (data no histórico, data no futuro, dias antes em que o pico começa)
    "Natal": ("2025-12-24", "2026-12-24", 10),
    "Páscoa": ("2026-04-05", "2027-03-28", 12),
    "Dia das Mães": ("2026-05-10", "2027-05-09", 6),
    "Dia dos Namorados": ("2026-06-12", "2027-06-12", 4),
}


def _janela(data: str, dias_antes: int) -> pd.DatetimeIndex:
    fim = pd.Timestamp(data)
    return pd.date_range(fim - pd.Timedelta(days=dias_antes), fim, freq="D")


def _dias_comemorativos(coluna: int) -> dict[pd.Timestamp, str]:
    """Mapa data -> nome da data comemorativa (coluna 0 = histórico, 1 = futuro)."""
    mapa = {}
    for nome, (passado, futuro, dias) in DATAS_COMEMORATIVAS.items():
        for d in _janela((passado, futuro)[coluna], dias):
            mapa[d] = nome
    return mapa


def pedidos_por_dia(p: pd.DataFrame) -> pd.Series:
    dias = pd.date_range(p["data"].min(), p["data"].max(), freq="D")
    return p.groupby("data").size().reindex(dias, fill_value=0).astype(float)


def ajustar_modelo(serie: pd.Series) -> dict:
    """Aprende os efeitos a partir de uma série diária de pedidos."""
    comemorativos = _dias_comemorativos(0)
    df = pd.DataFrame({"pedidos": serie})
    df["t"] = (df.index - df.index[0]).days
    df["dia_semana"] = df.index.dayofweek
    df["mes"] = df.index.month
    df["data_especial"] = df.index.map(comemorativos.get)
    normal = df[df["data_especial"].isna()]

    # (a) efeito do dia da semana: média do dia / média geral (dias normais)
    efeito_semana = normal.groupby("dia_semana")["pedidos"].mean() / normal["pedidos"].mean()

    # (b) tendência: reta ajustada nos dias normais, já sem o efeito do dia da semana
    ajustado = normal["pedidos"] / normal["dia_semana"].map(efeito_semana)
    inclinacao, intercepto = np.polyfit(normal["t"], ajustado, 1)

    def base(t):
        return intercepto + inclinacao * t

    # (c) efeito do mês: o que sobra depois da tendência e do dia da semana
    resto = ajustado / base(normal["t"])
    efeito_mes = resto.groupby(normal["mes"]).mean()

    # (d) efeito de cada data comemorativa: quanto o movimento cresce na janela
    esperado = base(df["t"]) * df["dia_semana"].map(efeito_semana) * df["mes"].map(efeito_mes)
    efeito_data = (df["pedidos"] / esperado).groupby(df["data_especial"]).mean()

    # (e) incerteza: quanto o dia real costuma variar em torno do previsto
    erro_relativo = (normal["pedidos"] / esperado[normal.index] - 1).std()

    return {"inicio": df.index[0], "inclinacao": inclinacao, "intercepto": intercepto,
            "efeito_semana": efeito_semana, "efeito_mes": efeito_mes,
            "efeito_data": efeito_data, "erro_relativo": erro_relativo}


def prever(modelo: dict, inicio, fim, coluna_datas: int = 1) -> pd.DataFrame:
    dias = pd.date_range(inicio, fim, freq="D")
    comemorativos = _dias_comemorativos(coluna_datas)
    t = (dias - modelo["inicio"]).days
    base = modelo["intercepto"] + modelo["inclinacao"] * t
    semana = dias.dayofweek.map(modelo["efeito_semana"]).to_numpy()
    mes = dias.month.map(lambda m: modelo["efeito_mes"].get(m, 1.0)).to_numpy(dtype=float)
    data_esp = [comemorativos.get(d) for d in dias]
    efeito = np.array([modelo["efeito_data"].get(n, 1.0) if n else 1.0 for n in data_esp])
    previsto = np.asarray(base) * semana * mes * efeito
    return pd.DataFrame({"data": dias, "previsto": previsto, "data_especial": data_esp})


def testar_modelo(serie: pd.Series, semanas_teste: int = 8) -> dict:
    """Backtest: treina sem as últimas semanas e compara a previsão com o real."""
    corte = serie.index[-1] - pd.Timedelta(weeks=semanas_teste)
    modelo = ajustar_modelo(serie[serie.index <= corte])
    prev = prever(modelo, corte + pd.Timedelta(days=1), serie.index[-1], coluna_datas=0)
    real = serie[serie.index > corte]
    diario = pd.DataFrame({"real": real.to_numpy(), "previsto": prev["previsto"].to_numpy()},
                          index=real.index)
    semanal = diario.resample("W").agg(["sum", "size"])
    completas = semanal[("real", "size")] == 7          # só semanas inteiras
    semanal = pd.DataFrame({"real": semanal.loc[completas, ("real", "sum")],
                            "previsto": semanal.loc[completas, ("previsto", "sum")]})
    erro = (abs(semanal["previsto"] - semanal["real"]) / semanal["real"]).mean()
    return {"erro_medio_semanal": erro, "semanas": semanas_teste, "comparacao": semanal}


def previsao_completa(p: pd.DataFrame, itens: pd.DataFrame,
                      inicio="2026-12-01", fim="2027-01-31") -> dict:
    serie = pedidos_por_dia(p)
    modelo = ajustar_modelo(serie)
    prev = prever(modelo, inicio, fim)
    z = 1.28  # faixa de 80%
    prev["minimo"] = prev["previsto"] * (1 - z * modelo["erro_relativo"])
    prev["maximo"] = prev["previsto"] * (1 + z * modelo["erro_relativo"])

    # Ticket médio do mesmo mês no ano anterior, para estimar faturamento
    ticket_mes = p.groupby(p["data"].dt.month)["valor_bruto"].mean()
    prev["faturamento"] = prev["previsto"] * prev["data"].dt.month.map(ticket_mes).fillna(
        p["valor_bruto"].mean())

    # Semana do Natal: comparar com o mesmo período do ano passado
    natal = prev[prev["data_especial"] == "Natal"]
    natal_passado = serie[serie.index.isin(_janela("2025-12-24", 10))]

    # Panetones: quantos saíram por pedido na janela do Natal passado
    janela = set(_janela("2025-12-24", 10))
    ped_natal = p[p["data"].isin(janela)]["id_pedido"]
    panetones = itens[(itens["id_pedido"].isin(ped_natal))
                      & (itens["produto"] == "Panetone Artesanal")]["quantidade"].sum()
    panetone_por_pedido = panetones / len(ped_natal) if len(ped_natal) else 0

    # Semana normal de referência: média semanal de out–nov
    normal = serie[(serie.index >= "2026-10-01") & (serie.index <= "2026-11-30")]
    semana_normal = normal.mean() * 7

    return {
        "historico": serie,
        "previsao": prev,
        "teste": testar_modelo(serie),
        "efeito_semana": modelo["efeito_semana"],
        "efeito_data": modelo["efeito_data"],
        "pedidos_dezembro": prev.loc[prev["data"].dt.month == 12, "previsto"].sum(),
        "faturamento_dezembro": prev.loc[prev["data"].dt.month == 12, "faturamento"].sum(),
        "pedidos_janeiro": prev.loc[prev["data"].dt.month == 1, "previsto"].sum(),
        "pedidos_natal": natal["previsto"].sum(),
        "pedidos_natal_passado": natal_passado.sum(),
        "dias_natal": len(natal),
        "pico_natal": natal.loc[natal["previsto"].idxmax(), "data"] if len(natal) else None,
        "panetones_natal": natal["previsto"].sum() * panetone_por_pedido,
        "semana_normal": semana_normal,
    }


# ---------------------------------------------------------------------------
# 2. SEGMENTAÇÃO DE CLIENTES (RFM)
# ---------------------------------------------------------------------------
# R = Recência (há quantos dias comprou pela última vez)
# F = Frequência (quantos pedidos fez)
# M = Valor (quanto gastou no total)
# Faixas fixas, fáceis de explicar para o dono do negócio.

FAIXAS_R = [-1, 30, 60, 120, 240, np.inf]      # dias desde a última compra
NOTAS_R = [5, 4, 3, 2, 1]
FAIXAS_F = [0, 1, 2, 3, 5, np.inf]             # número de pedidos
NOTAS_F = [1, 2, 3, 4, 5]

SEGMENTOS = {
    "Campeões": ("Compram sempre e compraram há pouco",
                 "Programa de fidelidade e pedido de avaliação no Google"),
    "Fiéis": ("Compram com frequência",
              "Lançamentos em primeira mão e brinde no aniversário"),
    "Novos": ("Primeiras compras, bem recentes",
              "Mensagem de boas-vindas e cupom para a 2ª compra"),
    "Em risco": ("Compravam bastante, mas sumiram",
                 "Mensagem pessoal no WhatsApp com oferta de reconquista"),
    "Precisam de atenção": ("Compras médias, esfriando",
                            "Cardápio da semana e combos sazonais"),
    "Perdidos": ("Uma ou duas compras, há muito tempo",
                 "Só campanhas grandes (Natal, Páscoa); não gastar muito aqui"),
}
ORDEM_SEGMENTOS = list(SEGMENTOS)


def _segmento(r: int, f: int) -> str:
    if r >= 4 and f >= 4:
        return "Campeões"
    if f >= 4 and r >= 3:
        return "Fiéis"
    if r >= 4 and f <= 2:
        return "Novos"
    if r <= 2 and f >= 3:
        return "Em risco"
    if r <= 2 and f <= 2:
        return "Perdidos"
    return "Precisam de atenção"


def rfm(p: pd.DataFrame, data_referencia) -> pd.DataFrame:
    ref = pd.Timestamp(data_referencia)
    p = p[p["data"] <= ref]
    clientes = p.groupby("id_cliente").agg(
        ultima_compra=("data", "max"), pedidos=("id_pedido", "size"),
        valor_total=("valor_bruto", "sum"),
        canal_principal=("canal", lambda s: s.value_counts().index[0]))
    clientes["recencia_dias"] = (ref - clientes["ultima_compra"]).dt.days
    clientes["R"] = pd.cut(clientes["recencia_dias"], FAIXAS_R, labels=NOTAS_R).astype(int)
    clientes["F"] = pd.cut(clientes["pedidos"], FAIXAS_F, labels=NOTAS_F).astype(int)
    clientes["segmento"] = [_segmento(r, f) for r, f in zip(clientes["R"], clientes["F"])]
    return clientes


def resumo_segmentos(clientes: pd.DataFrame) -> pd.DataFrame:
    total_valor = clientes["valor_total"].sum()
    r = (clientes.groupby("segmento")
                 .agg(clientes=("pedidos", "size"), valor=("valor_total", "sum"),
                      pedidos_medios=("pedidos", "mean"), dias_sem_comprar=("recencia_dias", "median"))
                 .reindex(ORDEM_SEGMENTOS).dropna(subset=["clientes"]).reset_index())
    r["pct_clientes"] = r["clientes"] / r["clientes"].sum()
    r["pct_valor"] = r["valor"] / total_valor
    r["quem_sao"] = r["segmento"].map(lambda s: SEGMENTOS[s][0])
    r["acao"] = r["segmento"].map(lambda s: SEGMENTOS[s][1])
    return r


def canal_por_segmento(clientes: pd.DataFrame) -> pd.DataFrame:
    t = pd.crosstab(clientes["segmento"], clientes["canal_principal"], normalize="index")
    return t.reindex([s for s in ORDEM_SEGMENTOS if s in t.index])
