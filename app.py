"""
Dashboard de Vendas e Atendimento — Doce Lume Confeitaria (negócio fictício)

Como rodar no seu computador (dentro da pasta do projeto):
    streamlit run app.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import analises as an
from src import metricas as m

PASTA = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Identidade visual
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Doce Lume | Dashboard de Vendas", page_icon="🧁", layout="wide")

MARCA = "#8c2f52"        # vinho-framboesa da Doce Lume (só na marca, nunca em gráfico)
MARCA_CLARA = "#f6eaef"
TINTA = "#191919"
TINTA_2 = "#666666"
GRADE = "#e7e7e7"
# Cores dos gráficos: paleta validada para daltonismo (cada canal sempre na mesma cor)
COR_CANAL = {"WhatsApp": "#257de0", "Instagram": "#f47230", "iFood": "#00b894"}
ORDEM_CANAIS = ["WhatsApp", "Instagram", "iFood"]
AZUL = "#257de0"
LARANJA = "#f47230"
ESCALA_AZUL = ["#f4f9ff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

LOGO = f"""
<svg width="44" height="44" viewBox="0 0 44 44" xmlns="http://www.w3.org/2000/svg" aria-label="Doce Lume">
  <circle cx="22" cy="22" r="22" fill="{MARCA}"/>
  <path d="M22 9c4 5 7 8.5 7 13a7 7 0 0 1-14 0c0-4.5 3-8 7-13z" fill="#fff"/>
  <path d="M22 17c2 2.6 3.2 4.3 3.2 6.2a3.2 3.2 0 0 1-6.4 0c0-1.9 1.2-3.6 3.2-6.2z" fill="{MARCA}" opacity=".35"/>
  <rect x="13" y="31" width="18" height="3" rx="1.5" fill="#fff"/>
</svg>"""

st.markdown(f"""
<style>
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{display: none;}}
[data-testid="stHeader"] {{background: transparent;}}
.block-container {{padding-top: 1.6rem; max-width: 1320px;}}
[data-testid="stSidebar"] {{background: #fbf8f6; border-right: 1px solid rgba(11,11,11,.06);}}
h3 {{font-size: 1.08rem !important; font-weight: 650 !important; color: {TINTA};}}
.dl-topo {{display:flex; align-items:center; gap:16px; padding: 6px 0 18px 0;
          border-bottom: 1px solid rgba(11,11,11,.08); margin-bottom: 18px;}}
.dl-topo h1 {{font-size: 1.55rem; line-height:1.2; margin:0; padding:0; color:{TINTA}; font-weight:700;}}
.dl-topo p {{margin:2px 0 0 0; color:{TINTA_2}; font-size:.92rem;}}
.dl-selo {{margin-left:auto; background:{MARCA_CLARA}; color:{MARCA}; font-size:.78rem; font-weight:600;
          padding:4px 10px; border-radius:999px; white-space:nowrap;}}
.kpi {{background:#fff; border:1px solid rgba(11,11,11,.09); border-radius:14px; padding:14px 16px 10px; margin-bottom:14px;}}
.kpi .rot {{font-size:.8rem; color:{TINTA_2}; letter-spacing:.01em;}}
.kpi .val {{font-size:1.65rem; font-weight:680; color:{TINTA}; margin:2px 0 4px; white-space:nowrap;}}
.kpi .var {{font-size:.76rem; display:inline-block; padding:2px 8px; border-radius:999px; font-weight:600;}}
.kpi .var.sobe {{color:#006c10; background:#e9f5eb;}}
.kpi .var.desce {{color:#b42318; background:#fdeceb;}}
.kpi .var.neutro {{color:{TINTA_2}; background:#f1f1f1;}}
.kpi .ref {{font-size:.74rem; color:{TINTA_2}; margin-left:6px;}}
.kpi svg {{display:block; margin-top:8px; width:100%; height:30px;}}
.cartao {{background:#fff; border:1px solid rgba(11,11,11,.09); border-radius:14px; padding:18px 18px 16px; height:100%;}}
.cartao .eti {{font-size:.72rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:{MARCA};}}
.cartao h4 {{font-size:1.02rem; margin:6px 0 10px; color:{TINTA}; line-height:1.3;}}
.cartao .num {{font-size:1.9rem; font-weight:720; color:{TINTA}; line-height:1.1;}}
.cartao .leg {{font-size:.82rem; color:{TINTA_2}; margin:4px 0 12px;}}
.cartao .txt {{font-size:.88rem; color:#333; margin-bottom:12px;}}
.cartao .acao {{background:{MARCA_CLARA}; border-radius:10px; padding:10px 12px; font-size:.86rem; color:#3b1a27;}}
.cartao .acao b {{color:{MARCA};}}
.faixa {{background:#fff; border:1px solid rgba(11,11,11,.09); border-left:4px solid {MARCA};
         border-radius:12px; padding:14px 18px; margin-top:16px; font-size:.92rem;}}
.nota {{font-size:.82rem; color:{TINTA_2};}}
</style>
""", unsafe_allow_html=True)


def estilo(fig: go.Figure, altura: int = 340) -> go.Figure:
    """Padrão visual de todos os gráficos: limpo, grade discreta, números em pt-BR."""
    fig.update_layout(
        height=altura, margin=dict(l=4, r=8, t=48, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", color=TINTA, size=12),
        separators=",.", barcornerradius=4, bargap=0.35,
        # legenda acima da área do gráfico, sem invadir as barras
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, xanchor="left",
                    title_text="", font=dict(color=TINTA_2)),
        hoverlabel=dict(bgcolor="white", font_color=TINTA, bordercolor=GRADE),
    )
    fig.update_xaxes(showgrid=False, linecolor="#c2c2c2", tickfont=dict(color=TINTA_2),
                     title_font=dict(color=TINTA_2))
    fig.update_yaxes(gridcolor=GRADE, zeroline=False, tickfont=dict(color=TINTA_2),
                     title_font=dict(color=TINTA_2))
    return fig


def mostrar(fig: go.Figure) -> None:
    st.plotly_chart(fig, config={"displayModeBar": False})


def cartao_grafico(titulo: str):
    """Moldura branca com título para cada gráfico."""
    caixa = st.container(border=True)
    caixa.markdown(f"### {titulo}")
    return caixa


def minigrafico(valores) -> str:
    v = [x for x in valores if pd.notna(x)]
    if len(v) < 2:
        return ""
    lo, hi = min(v), max(v)
    amp = (hi - lo) or 1
    pts = [(i * 120 / (len(v) - 1), 28 - (x - lo) / amp * 24) for i, x in enumerate(v)]
    linha = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (f'<svg viewBox="-2 0 124 32" preserveAspectRatio="none">'
            f'<polyline points="{linha}" fill="none" stroke="{AZUL}" stroke-width="2" '
            f'vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>')


def cartao_kpi(coluna, rotulo, valor, serie, tipo="pct", ref=""):
    """Card do topo: valor, variação do último mês e minigráfico da tendência."""
    var_html = ""
    s = serie.dropna()
    if len(s) >= 2:
        atual, anterior = s.iloc[-1], s.iloc[-2]
        if tipo == "pct" and anterior:
            d = atual / anterior - 1
            texto = f"{'▲' if d >= 0 else '▼'} {m.numero(abs(d) * 100)}%"
        elif tipo == "pp":
            d = (atual - anterior) * 100
            texto = f"{'▲' if d >= 0 else '▼'} {m.numero(abs(d))} p.p."
        else:
            d = atual - anterior
            texto = f"{'▲' if d >= 0 else '▼'} {m.numero(abs(d), 2)}"
        classe = "neutro" if abs(d) < 1e-9 else ("sobe" if d > 0 else "desce")
        var_html = f'<span class="var {classe}">{texto}</span><span class="ref">{ref}</span>'
    coluna.markdown(
        f'<div class="kpi"><div class="rot">{rotulo}</div><div class="val">{valor}</div>'
        f'{var_html}{minigrafico(s.tolist())}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
@st.cache_data
def carregar():
    return m.carregar_dados(PASTA / "dados")


@st.cache_data
def calcular_previsao(canais: tuple):
    d = carregar()
    p = d["pedidos"][d["pedidos"]["canal"].isin(canais)]
    return an.previsao_completa(p, d["itens"])


dados = carregar()
data_min = dados["pedidos"]["data"].min().date()
data_max = dados["pedidos"]["data"].max().date()

# ---------------------------------------------------------------------------
# Barra lateral
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">{LOGO}'
                f'<div><b style="font-size:1.05rem">Doce Lume</b><br>'
                f'<span class="nota">Confeitaria · Belo Horizonte</span></div></div>',
                unsafe_allow_html=True)
    st.divider()
    periodo = st.date_input("Período", value=(data_min, data_max),
                            min_value=data_min, max_value=data_max, format="DD/MM/YYYY")
    canais = st.multiselect("Canais de venda", ORDEM_CANAIS, default=ORDEM_CANAIS)
    st.divider()
    st.markdown(
        '<div class="nota"><b>Sobre o projeto</b><br>Dashboard de portfólio de '
        '<b>Isabela Medeiros</b>, com dados <b>fictícios</b>. Python, pandas, Plotly e Streamlit.<br><br>'
        '<a href="https://github.com/imedeirosanalytics/dashboard-confeitaria" target="_blank">Código no GitHub</a>'
        ' · <a href="https://www.linkedin.com/in/isabela-medeiros-de-araujo" target="_blank">LinkedIn</a></div>',
        unsafe_allow_html=True)

# Enquanto a pessoa escolhe as datas, o seletor devolve só a data inicial
if isinstance(periodo, (tuple, list)) and len(periodo) == 2:
    inicio, fim = periodo
else:
    inicio = periodo[0] if isinstance(periodo, (tuple, list)) and periodo else data_min
    fim = data_max

if not canais:
    st.warning("Escolha pelo menos um canal de venda na barra lateral.")
    st.stop()

f = m.filtrar(dados, inicio, fim, canais)
if f["pedidos"].empty:
    st.warning("Não há pedidos para esse filtro. Tente aumentar o período.")
    st.stop()

ind = m.indicadores(f)
mensal = m.serie_mensal(f)
canais_diretos = [c for c in canais if c in ("WhatsApp", "Instagram")]
ref_mes = (f"{m.nome_mes(mensal.index[-1])} vs {m.nome_mes(mensal.index[-2])}"
           if len(mensal) >= 2 else "")

# ---------------------------------------------------------------------------
# Cabeçalho e indicadores
# ---------------------------------------------------------------------------
st.markdown(
    f'<div class="dl-topo">{LOGO}<div><h1>Vendas e Atendimento</h1>'
    f'<p>{inicio:%d/%m/%Y} a {fim:%d/%m/%Y} · {", ".join(canais)}</p></div>'
    f'<span class="dl-selo">Negócio e dados fictícios</span></div>', unsafe_allow_html=True)

l1 = st.columns(3)
l2 = st.columns(3)
cartao_kpi(l1[0], "Faturamento", m.reais(ind["faturamento"]), mensal["faturamento"], ref=ref_mes)
cartao_kpi(l1[1], "Pedidos", m.numero(ind["pedidos"]), mensal["pedidos"], ref=ref_mes)
cartao_kpi(l1[2], "Ticket médio", m.reais(ind["ticket_medio"], 2), mensal["ticket_medio"], ref=ref_mes)
cartao_kpi(l2[0], "Sobra após taxas e custos", m.reais(ind["lucro_bruto"]), mensal["lucro_bruto"], ref=ref_mes)
cartao_kpi(l2[1], "Conversas que viram pedido",
           m.pct(ind["conversao"]) if pd.notna(ind["conversao"]) else "—",
           mensal["conversao"], tipo="pp", ref=ref_mes)
cartao_kpi(l2[2], "Nota no Google",
           f"{m.numero(ind['nota_media'], 2)} ★" if pd.notna(ind["nota_media"]) else "—",
           mensal["nota_media"], tipo="abs", ref=ref_mes)
st.write("")

abas = st.tabs(["Resumo", "Vendas", "Canais", "Atendimento", "Reputação", "Clientes", "Previsão"])
aba_resumo, aba_vendas, aba_canais, aba_atend, aba_rep, aba_cli, aba_prev = abas

# Cálculos usados em mais de uma aba
comp = m.comparativo_canais(f["pedidos"]).set_index("canal")
recompra = m.recompra_por_canal(f["pedidos"]).set_index("canal")
perdas = m.vendas_perdidas(f["atendimentos"], f["pedidos"])
noite = m.conversas_noturnas(f["atendimentos"])
base_rfm = dados["pedidos"][dados["pedidos"]["canal"].isin(canais)]
clientes = an.rfm(base_rfm, fim)
segmentos = an.resumo_segmentos(clientes).set_index("segmento")
prev = calcular_previsao(tuple(canais))

# ---------------------------------------------------------------------------
# Aba 1 — Resumo para o dono
# ---------------------------------------------------------------------------
with aba_resumo:
    st.markdown('<p class="nota">Os três problemas que mais pesam no caixa, com o tamanho de cada um '
                'e o que fazer. Os números mudam junto com os filtros.</p>', unsafe_allow_html=True)

    cartoes = []
    if canais_diretos and pd.notna(perdas["conv_rapida"]):
        cartoes.append(dict(
            eti="Atendimento", titulo="Clientes desistem quando a resposta demora",
            num=m.reais(perdas["receita_perdida"]), leg="em vendas perdidas no período (estimativa)",
            txt=f"Respondendo em até 15 min, {m.pct(perdas['conv_rapida'])} das conversas viram pedido. "
                f"Depois de 1 hora, só {m.pct(perdas['conv_lenta'])}. "
                f"{m.pct(noite['pct_noite'])} das mensagens chegam depois das 19h.",
            acao="Resposta automática fora do horário e cardápio online com o pedido pronto para o WhatsApp."))
    if "iFood" in comp.index and len(comp) > 1:
        outros = comp.drop(index="iFood")
        sobra_direto = outros["lucro_bruto"].sum() / outros["faturamento"].sum() * 100
        volta = (f" Só {m.pct(recompra.loc['iFood', 'taxa_recompra'])} dos clientes do app voltam a comprar."
                 if "iFood" in recompra.index else "")
        cartoes.append(dict(
            eti="Canais", titulo="O iFood vende muito, mas deixa pouco",
            num=m.reais(comp.loc["iFood", "sobra_a_cada_100"], 2),
            leg=f"sobram a cada R$ 100 no iFood ({m.reais(sobra_direto, 2)} nos canais diretos)",
            txt=f"O app traz {m.pct(comp.loc['iFood', 'participacao_pedidos'])} dos pedidos, mas só "
                f"{m.pct(comp.loc['iFood', 'participacao_lucro'])} do que sobra para a loja.{volta}",
            acao="Cartão na embalagem com cupom para o próximo pedido pelo WhatsApp."))
    if "Em risco" in segmentos.index:
        s = segmentos.loc["Em risco"]
        cartoes.append(dict(
            eti="Clientes", titulo="Clientes valiosos estão sumindo",
            num=m.numero(s["clientes"]), leg="clientes frequentes sem comprar há meses",
            txt=f"Eles compraram em média {m.numero(s['pedidos_medios'], 1)} vezes e estão há "
                f"{m.numero(s['dias_sem_comprar'])} dias sem voltar. Já gastaram "
                f"{m.reais(s['valor'])}, ou {m.pct(s['pct_valor'])} de todo o faturamento.",
            acao="Mensagem pessoal no WhatsApp com uma oferta de reconquista."))
    if len(cartoes) < 3 and not f["avaliacoes"].empty:
        cartoes.append(dict(
            eti="Reputação", titulo="Atrasos derrubam a nota no Google",
            num=m.pct(f["avaliacoes"]["respondida_pela_loja"].mean()),
            leg="das avaliações recebem resposta da loja",
            txt=f"Nota média de {m.numero(ind['nota_media'], 2)}. Atraso na entrega é o principal motivo "
                "das notas baixas.",
            acao="Responder todas as avaliações e pedir avaliação logo após cada entrega."))

    colunas = st.columns(len(cartoes[:3])) if cartoes else []
    for i, (col, c) in enumerate(zip(colunas, cartoes[:3]), start=1):
        col.markdown(
            f'<div class="cartao"><div class="eti">{i} · {c["eti"]}</div><h4>{c["titulo"]}</h4>'
            f'<div class="num">{c["num"]}</div><div class="leg">{c["leg"]}</div>'
            f'<div class="txt">{c["txt"]}</div><div class="acao"><b>O que fazer:</b> {c["acao"]}</div></div>',
            unsafe_allow_html=True)

    if prev["dias_natal"]:
        cresc = prev["pedidos_natal"] / prev["pedidos_natal_passado"] - 1 if prev["pedidos_natal_passado"] else 0
        st.markdown(
            f'<div class="faixa">🎄 <b>Próximo pico: Natal.</b> A previsão é de '
            f'<b>{m.numero(prev["pedidos_natal"])} pedidos</b> entre 14 e 24/12 '
            f'({"+" if cresc >= 0 else "−"}{m.pct(abs(cresc))} sobre o Natal passado), com pico no dia '
            f'{prev["pico_natal"]:%d/%m}. Abra as encomendas e reforce a equipe com antecedência. '
            f'Detalhes na aba <b>Previsão</b>.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Aba 2 — Vendas
# ---------------------------------------------------------------------------
with aba_vendas:
    with cartao_grafico("Como as vendas evoluem mês a mês"):
        fm = m.faturamento_mensal(f["pedidos"])
        fig = px.bar(fm, x="mes", y="faturamento", color="canal",
                     color_discrete_map=COR_CANAL, category_orders={"canal": ORDEM_CANAIS},
                     labels={"mes": "", "faturamento": "Faturamento (R$)", "canal": "Canal"},
                     custom_data=["canal", "pedidos"])
        fig.update_traces(hovertemplate="<b>%{customdata[0]}</b><br>%{x|%m/%Y}<br>"
                                        "R$ %{y:,.0f}<br>%{customdata[1]} pedidos<extra></extra>",
                          marker_line_color="white", marker_line_width=2)
        fig.update_xaxes(dtick="M1", tickformat="%m/%y")
        mostrar(estilo(fig))
        st.caption("Picos nas datas comemorativas: Natal (dez), Páscoa (mar/abr), Dia das Mães (mai) e "
                   "Dia dos Namorados (jun). Janeiro e fevereiro são os meses mais fracos.")

    col_a, col_b = st.columns([1.15, 1])
    with col_a, cartao_grafico("Quando os pedidos chegam"):
        calor = m.mapa_de_calor(f["pedidos"])
        fig = px.imshow(calor, color_continuous_scale=ESCALA_AZUL, aspect="auto",
                        labels=dict(x="Hora do dia", y="", color="Pedidos/dia"))
        fig.update_traces(hovertemplate="%{y}, %{x}h<br>%{z:.1f} pedidos em média<extra></extra>",
                          xgap=2, ygap=2)
        fig.update_xaxes(dtick=1, ticksuffix="h")
        fig = estilo(fig, 320)
        fig.update_yaxes(showgrid=False)
        mostrar(fig)
        st.caption("Média de pedidos por dia da semana e hora. Quanto mais escuro, mais movimento.")
    with col_b, cartao_grafico("Produtos que mais faturam"):
        ranking = m.ranking_produtos(f["itens"]).head(8).sort_values("faturamento")
        fig = px.bar(ranking, x="faturamento", y="produto", orientation="h",
                     labels={"faturamento": "Faturamento (R$)", "produto": ""},
                     custom_data=["quantidade", "participacao"])
        fig.update_traces(marker_color=AZUL,
                          hovertemplate="<b>%{y}</b><br>R$ %{x:,.0f}<br>%{customdata[0]} unidades"
                                        "<br>%{customdata[1]:.0%} do faturamento<extra></extra>")
        mostrar(estilo(fig, 320))

# ---------------------------------------------------------------------------
# Aba 3 — Canais
# ---------------------------------------------------------------------------
with aba_canais:
    with cartao_grafico("De cada R$ 100 vendidos, quanto sobra para a confeitaria?"):
        base = comp.reindex([c for c in ORDEM_CANAIS if c in canais]).reset_index()
        base["Taxas"] = 100 * base["taxas"] / base["faturamento"]
        base["Ingredientes e embalagem"] = 100 * base["custo_produtos"] / base["faturamento"]
        base["Sobra"] = base["sobra_a_cada_100"]
        longo = base.melt(id_vars="canal", value_vars=["Sobra", "Ingredientes e embalagem", "Taxas"],
                          var_name="parte", value_name="reais")
        fig = px.bar(longo, x="canal", y="reais", color="parte",
                     color_discrete_map={"Sobra": AZUL, "Ingredientes e embalagem": "#b6d5f8",
                                         "Taxas": "#ec4647"},
                     labels={"canal": "", "reais": "R$ a cada R$ 100 vendidos", "parte": ""})
        fig.update_traces(hovertemplate="%{x}<br>%{fullData.name}: R$ %{y:.2f}<extra></extra>",
                          marker_line_color="white", marker_line_width=2)
        fig = estilo(fig)
        fig.update_layout(barcornerradius=0)
        mostrar(fig)
        tabela = pd.DataFrame({
            "Canal": comp.index,
            "Pedidos": comp["pedidos"].map(m.numero).to_numpy(),
            "Ticket médio": comp["ticket_medio"].map(lambda v: m.reais(v, 2)).to_numpy(),
            "Taxas pagas": comp["taxas"].map(m.reais).to_numpy(),
            "Sobra a cada R$ 100": comp["sobra_a_cada_100"].map(lambda v: m.reais(v, 2)).to_numpy(),
            "% dos pedidos": comp["participacao_pedidos"].map(m.pct).to_numpy(),
            "% da sobra": comp["participacao_lucro"].map(m.pct).to_numpy(),
        })
        st.dataframe(tabela, hide_index=True)
        st.caption("Taxas = comissão do iFood (estimada em 23%) + taxa de cartão. No WhatsApp e no "
                   "Instagram, a maior parte paga por Pix, sem taxa.")

    with cartao_grafico("Qual canal traz cliente que volta?"):
        rec = recompra.reset_index()
        fig = px.bar(rec, x="canal", y="taxa_recompra", color="canal",
                     color_discrete_map=COR_CANAL, category_orders={"canal": ORDEM_CANAIS},
                     labels={"canal": "Canal do primeiro pedido", "taxa_recompra": "Clientes que voltaram"},
                     custom_data=["clientes", "voltaram"], text="taxa_recompra")
        fig.update_traces(texttemplate="%{y:.0%}", textposition="outside",
                          hovertemplate="%{x}<br>%{customdata[1]} de %{customdata[0]} clientes "
                                        "voltaram<extra></extra>")
        fig.update_yaxes(tickformat=".0%", range=[0, max(0.6, rec["taxa_recompra"].max() * 1.2)])
        fig = estilo(fig, 300)
        fig.update_layout(showlegend=False)
        mostrar(fig)

# ---------------------------------------------------------------------------
# Aba 4 — Atendimento
# ---------------------------------------------------------------------------
with aba_atend:
    if not canais_diretos:
        st.info("O atendimento é analisado só no WhatsApp e no Instagram. "
                "Inclua um desses canais no filtro para ver esta aba.")
    else:
        a = f["atendimentos"]
        with cartao_grafico("Quanto mais a resposta demora, mais o cliente desiste"):
            conv = m.conversao_por_tempo(a)
            fig = px.bar(conv, x="faixa_resposta", y="conversao", text="conversao",
                         labels={"faixa_resposta": "Tempo até a primeira resposta",
                                 "conversao": "Conversas que viraram pedido"},
                         custom_data=["conversas", "viraram_pedido"])
            fig.update_traces(marker_color=AZUL, texttemplate="%{y:.0%}", textposition="outside",
                              hovertemplate="%{x}<br>%{customdata[1]} de %{customdata[0]} "
                                            "conversas viraram pedido<extra></extra>")
            fig.update_yaxes(tickformat=".0%", range=[0, 0.85])
            mostrar(estilo(fig, 320))

        col_a, col_b = st.columns(2)
        with col_a, cartao_grafico("Tempo de resposta ao longo do dia"):
            por_hora = m.resposta_por_hora(a)
            fig = px.bar(por_hora, x="hora", y="mediana_min",
                         labels={"hora": "Hora em que a mensagem chegou", "mediana_min": "Minutos"},
                         custom_data=["conversas"])
            fig.update_traces(marker_color=AZUL,
                              hovertemplate="%{x}h<br>Resposta típica: %{y:,.0f} min"
                                            "<br>%{customdata[0]} conversas<extra></extra>")
            fig.update_yaxes(type="log", title="Tempo típico de resposta",
                             tickvals=[5, 15, 30, 60, 180, 600, 1200],
                             ticktext=["5 min", "15 min", "30 min", "1 h", "3 h", "10 h", "20 h"])
            fig.update_xaxes(dtick=1, ticksuffix="h")
            mostrar(estilo(fig, 300))
            st.caption("A escala vertical cresce em saltos para caber tudo. Depois das 19h, na maioria "
                       "das vezes a resposta só sai na manhã seguinte.")
        with col_b, cartao_grafico("Dinheiro que ficou na mesa"):
            c1, c2 = st.columns(2)
            c1.metric("Vendas perdidas (estimativa)", m.reais(perdas["receita_perdida"]))
            c2.metric("Pedidos perdidos", m.numero(perdas["pedidos_perdidos"]))
            st.caption(
                f"**Como calculamos:** {m.numero(perdas['conversas_lentas'])} conversas esperaram mais de "
                f"1 hora e só {m.pct(perdas['conv_lenta'])} viraram pedido. Respondendo em até 15 minutos, "
                f"{m.pct(perdas['conv_rapida'])} viram pedido. A diferença, multiplicada pelo ticket médio "
                "do WhatsApp/Instagram, é a estimativa.")
            if pd.notna(noite["pct_noite"]):
                st.caption(f"**À noite:** {m.pct(noite['pct_noite'])} das conversas chegam depois das 19h e "
                           f"só {m.pct(noite['conv_noite'])} viram pedido (de dia: {m.pct(noite['conv_dia'])}).")

# ---------------------------------------------------------------------------
# Aba 5 — Reputação
# ---------------------------------------------------------------------------
with aba_rep:
    r = f["avaliacoes"]
    if r.empty:
        st.info("Não há avaliações para esse filtro.")
    else:
        col_a, col_b = st.columns(2)
        with col_a, cartao_grafico("Nota média no Google por mês"):
            nm = m.nota_mensal(r)
            fig = px.line(nm, x="mes", y="nota_media", markers=True,
                          labels={"mes": "", "nota_media": "Nota média"}, custom_data=["avaliacoes"])
            fig.update_traces(line=dict(color=AZUL, width=2), marker=dict(size=8),
                              hovertemplate="%{x|%m/%Y}<br>Nota %{y:.2f}<br>%{customdata[0]} "
                                            "avaliações<extra></extra>")
            fig.update_yaxes(range=[3.8, 5])
            fig.update_xaxes(dtick="M1", tickformat="%m/%y")
            mostrar(estilo(fig, 300))
            st.caption("Nos meses de mais movimento, a cozinha cheia atrasa entregas e a nota tende a cair.")
        with col_b, cartao_grafico("Atraso na entrega derruba a nota"):
            na = m.nota_por_atraso(r, f["pedidos"])
            fig = px.bar(na, x="faixa_atraso", y="nota_media", text="nota_media",
                         labels={"faixa_atraso": "Atraso na entrega", "nota_media": "Nota média"},
                         custom_data=["avaliacoes"])
            fig.update_traces(marker_color=AZUL, texttemplate="%{y:.2f}", textposition="outside",
                              hovertemplate="%{x}<br>Nota %{y:.2f}<br>%{customdata[0]} avaliações<extra></extra>")
            fig.update_yaxes(range=[0, 5.4])
            mostrar(estilo(fig, 300))

        col_c, col_d = st.columns(2)
        with col_c, cartao_grafico("Por que as notas baixas (1 a 3) acontecem"):
            mot = m.motivos_negativos(r).sort_values("avaliacoes")
            fig = px.bar(mot, x="avaliacoes", y="motivo", orientation="h",
                         labels={"avaliacoes": "Avaliações", "motivo": ""}, custom_data=["participacao"])
            fig.update_traces(marker_color=AZUL,
                              hovertemplate="%{y}<br>%{x} avaliações (%{customdata[0]:.0%})<extra></extra>")
            mostrar(estilo(fig, 280))
        with col_d, cartao_grafico("A loja responde as avaliações?"):
            st.metric("Avaliações respondidas pela loja", m.pct(r["respondida_pela_loja"].mean()))
            st.caption("Responder avaliações, inclusive as boas, mostra cuidado para quem pesquisa a loja "
                       "no Google antes de comprar.")

# ---------------------------------------------------------------------------
# Aba 6 — Clientes (segmentação RFM)
# ---------------------------------------------------------------------------
with aba_cli:
    st.markdown(
        f'<p class="nota">Cada cliente recebe uma nota de <b>Recência</b> (há quanto tempo comprou) e de '
        f'<b>Frequência</b> (quantas vezes comprou). A combinação define o grupo e a ação certa para cada um. '
        f'Considera todo o histórico até {fim:%d/%m/%Y}.</p>', unsafe_allow_html=True)
    seg = segmentos.reset_index()
    col_a, col_b = st.columns([1.1, 1])
    with col_a, cartao_grafico("Quantos clientes x quanto faturam"):
        longo = seg.melt(id_vars="segmento", value_vars=["pct_clientes", "pct_valor"],
                         var_name="medida", value_name="pct")
        longo["medida"] = longo["medida"].map({"pct_clientes": "% dos clientes",
                                               "pct_valor": "% do faturamento"})
        fig = px.bar(longo, x="pct", y="segmento", color="medida", barmode="group", orientation="h",
                     color_discrete_map={"% dos clientes": AZUL, "% do faturamento": LARANJA},
                     category_orders={"segmento": an.ORDEM_SEGMENTOS},
                     labels={"pct": "", "segmento": "", "medida": ""})
        fig.update_traces(hovertemplate="%{y}<br>%{fullData.name}: %{x:.0%}<extra></extra>")
        fig.update_xaxes(tickformat=".0%")
        mostrar(estilo(fig, 340))
    with col_b, cartao_grafico("Por onde cada grupo costuma comprar"):
        cps = an.canal_por_segmento(clientes).reset_index().melt(
            id_vars="segmento", var_name="canal", value_name="pct")
        fig = px.bar(cps, x="pct", y="segmento", color="canal", orientation="h",
                     color_discrete_map=COR_CANAL,
                     category_orders={"segmento": an.ORDEM_SEGMENTOS, "canal": ORDEM_CANAIS},
                     labels={"pct": "", "segmento": "", "canal": ""})
        fig.update_traces(hovertemplate="%{y}<br>%{fullData.name}: %{x:.0%}<extra></extra>",
                          marker_line_color="white", marker_line_width=2)
        fig.update_xaxes(tickformat=".0%", range=[0, 1])
        fig = estilo(fig, 340)
        fig.update_layout(barcornerradius=0)
        mostrar(fig)

    with cartao_grafico("Grupos de clientes e o que fazer com cada um"):
        st.dataframe(pd.DataFrame({
            "Grupo": seg["segmento"],
            "Quem são": seg["quem_sao"],
            "Clientes": seg["clientes"].map(m.numero),
            "% do faturamento": seg["pct_valor"].map(m.pct),
            "Dias sem comprar (mediana)": seg["dias_sem_comprar"].map(m.numero),
            "O que fazer": seg["acao"],
        }), hide_index=True)
        st.caption("Faixas usadas: Recência 5 = comprou nos últimos 30 dias … 1 = há mais de 240 dias. "
                   "Frequência 1 = um pedido … 5 = seis pedidos ou mais.")

# ---------------------------------------------------------------------------
# Aba 7 — Previsão
# ---------------------------------------------------------------------------
with aba_prev:
    st.markdown('<p class="nota">Previsão de pedidos para dezembro/2026 e janeiro/2027, usando todo o '
                'histórico dos canais selecionados.</p>', unsafe_allow_html=True)
    k = st.columns(4)
    cresc = (prev["pedidos_natal"] / prev["pedidos_natal_passado"] - 1) if prev["pedidos_natal_passado"] else 0
    k[0].metric("Pedidos em dez/26", m.numero(prev["pedidos_dezembro"]))
    k[1].metric("Faturamento em dez/26", m.reais(prev["faturamento_dezembro"]))
    k[2].metric("Natal (14 a 24/12)", m.numero(prev["pedidos_natal"]),
                delta=f"{'+' if cresc >= 0 else '−'}{m.pct(abs(cresc))} vs Natal 2025",
                delta_color="off")
    k[3].metric("Panetones no Natal", m.numero(prev["panetones_natal"]),
                help="Panetones vendidos por pedido no Natal passado × pedidos previstos.")

    with cartao_grafico("Pedidos por dia: histórico e previsão"):
        hist = prev["historico"]
        hist = hist[hist.index >= "2026-07-01"].rolling(7, min_periods=1).mean()
        pv = prev["previsao"].copy()
        for col in ["previsto", "minimo", "maximo"]:
            pv[col] = pv[col].rolling(7, min_periods=1, center=True).mean()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=pd.concat([pv["data"], pv["data"][::-1]]),
                                 y=pd.concat([pv["maximo"], pv["minimo"][::-1]]),
                                 fill="toself", fillcolor="rgba(244,114,48,.15)", line=dict(width=0),
                                 hoverinfo="skip", name="Faixa provável (80%)"))
        fig.add_trace(go.Scatter(x=hist.index, y=hist.to_numpy(), name="Histórico (média de 7 dias)",
                                 line=dict(color=AZUL, width=2),
                                 hovertemplate="%{x|%d/%m/%Y}<br>%{y:.1f} pedidos/dia<extra></extra>"))
        fig.add_trace(go.Scatter(x=pv["data"], y=pv["previsto"], name="Previsão",
                                 line=dict(color=LARANJA, width=2, dash="dash"),
                                 hovertemplate="%{x|%d/%m/%Y}<br>%{y:.1f} pedidos/dia<extra></extra>"))
        fig.add_vrect(x0="2026-12-14", x1="2026-12-24", fillcolor="#f2a600", opacity=0.12, line_width=0,
                      annotation_text="Natal", annotation_position="top left",
                      annotation_font_color=TINTA_2)
        fig.update_yaxes(title="Pedidos por dia", rangemode="tozero")
        fig.update_xaxes(dtick="M1", tickformat="%m/%y")
        mostrar(estilo(fig, 360))

    col_a, col_b = st.columns(2)
    with col_a, cartao_grafico("A previsão funciona? Teste com o passado"):
        t = prev["teste"]["comparacao"].reset_index().rename(columns={"index": "semana"})
        t = t.rename(columns={t.columns[0]: "semana"})
        fig = go.Figure()
        fig.add_trace(go.Bar(x=t["semana"], y=t["real"], name="Real", marker_color=AZUL,
                             hovertemplate="Semana até %{x|%d/%m}<br>Real: %{y:.0f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=t["semana"], y=t["previsto"], name="Previsto", mode="lines+markers",
                                 line=dict(color=LARANJA, width=2), marker=dict(size=8),
                                 hovertemplate="Semana até %{x|%d/%m}<br>Previsto: %{y:.0f}<extra></extra>"))
        fig.update_yaxes(title="Pedidos por semana", rangemode="tozero")
        fig.update_xaxes(tickformat="%d/%m", title="Semana terminada em")
        mostrar(estilo(fig, 280))
        st.caption(f"O modelo foi treinado **sem** as últimas {prev['teste']['semanas']} semanas e depois "
                   f"comparado com o que aconteceu de verdade: errou em média "
                   f"**{m.pct(prev['teste']['erro_medio_semanal'])} por semana**.")
    with col_b, cartao_grafico("Quanto cada data comemorativa aumenta o movimento"):
        ef = prev["efeito_data"].sort_values()
        efd = pd.DataFrame({"data": ef.index, "aumento": ef.to_numpy() - 1})
        fig = px.bar(efd, x="aumento", y="data", orientation="h", text="aumento",
                     labels={"aumento": "", "data": ""})
        fig.update_traces(marker_color=AZUL, texttemplate="+%{x:.0%}", textposition="outside",
                          hovertemplate="%{y}<br>+%{x:.0%} de pedidos por dia<extra></extra>")
        fig.update_xaxes(tickformat=".0%", range=[0, max(1, efd["aumento"].max() * 1.25)])
        mostrar(estilo(fig, 280))
        st.caption("Aumento de pedidos por dia nas semanas que antecedem cada data, comparado a um dia "
                   "comum do mesmo mês.")

    with st.expander("Como a previsão foi feita"):
        st.markdown(
            "A previsão multiplica quatro efeitos, todos aprendidos com os 12 meses de histórico:\n\n"
            "1. **Tendência:** uma reta que mostra o crescimento do negócio ao longo do ano.\n"
            f"2. **Dia da semana:** sábado vende {m.pct(abs(prev['efeito_semana'][5] - 1))} "
            f"{'acima' if prev['efeito_semana'][5] >= 1 else 'abaixo'} da média; segunda, "
            f"{m.pct(abs(1 - prev['efeito_semana'][0]))} "
            f"{'abaixo' if prev['efeito_semana'][0] <= 1 else 'acima'}.\n"
            "3. **Mês:** janeiro e fevereiro são mais fracos (férias).\n"
            "4. **Datas comemorativas:** o aumento medido em cada data no ano passado.\n\n"
            "A faixa sombreada mostra onde o número real deve cair em 8 de cada 10 dias. Com mais anos de "
            "histórico, a previsão fica mais precisa.")
