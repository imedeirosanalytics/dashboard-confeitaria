"""
Dashboard de Vendas e Atendimento — Doce Lume Confeitaria (negócio fictício)

Como rodar no seu computador (dentro da pasta do projeto):
    streamlit run app.py
"""

from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import metricas as m

PASTA = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Aparência
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Doce Lume | Dashboard de Vendas", page_icon="🧁", layout="wide")

# Cada canal tem sempre a mesma cor em todos os gráficos
COR_CANAL = {"WhatsApp": "#257de0", "Instagram": "#f47230", "iFood": "#00b894"}
ORDEM_CANAIS = ["WhatsApp", "Instagram", "iFood"]
AZUL = "#257de0"
ESCALA_AZUL = ["#f4f9ff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
TINTA = "#191919"
TINTA_2 = "#666666"
GRADE = "#e7e7e7"


def estilo(fig: go.Figure, altura: int = 360) -> go.Figure:
    """Padrão visual de todos os gráficos: limpo, grade discreta, números em pt-BR."""
    fig.update_layout(
        height=altura, margin=dict(l=8, r=8, t=40, b=8),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", color=TINTA, size=13),
        separators=",.", barcornerradius=4, bargap=0.35,
        legend=dict(orientation="h", y=1.08, x=0, title_text="", font=dict(color=TINTA_2)),
        hoverlabel=dict(bgcolor="white", font_color=TINTA, bordercolor=GRADE),
    )
    fig.update_xaxes(showgrid=False, linecolor="#c2c2c2", tickfont=dict(color=TINTA_2), title_font=dict(color=TINTA_2))
    fig.update_yaxes(gridcolor=GRADE, zeroline=False, tickfont=dict(color=TINTA_2), title_font=dict(color=TINTA_2))
    return fig


def mostrar(fig: go.Figure) -> None:
    st.plotly_chart(fig, config={"displayModeBar": False})


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
@st.cache_data
def carregar():
    return m.carregar_dados(PASTA / "dados")


dados = carregar()
data_min = dados["pedidos"]["data"].min().date()
data_max = dados["pedidos"]["data"].max().date()

# ---------------------------------------------------------------------------
# Barra lateral: filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    periodo = st.date_input("Período", value=(data_min, data_max),
                            min_value=data_min, max_value=data_max, format="DD/MM/YYYY")
    canais = st.multiselect("Canais de venda", ORDEM_CANAIS, default=ORDEM_CANAIS)
    st.divider()
    st.caption(
        "**Sobre o projeto**  \n"
        "Dashboard de portfólio feito por **Isabela Medeiros** com dados **fictícios** "
        "de uma confeitaria de delivery em Belo Horizonte. "
        "Ferramentas: Python, pandas, Plotly e Streamlit."
    )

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
canais_diretos = [c for c in canais if c in ("WhatsApp", "Instagram")]

# ---------------------------------------------------------------------------
# Cabeçalho e indicadores
# ---------------------------------------------------------------------------
st.title("🧁 Doce Lume Confeitaria — Vendas e Atendimento")
st.caption(
    f"Período: {inicio:%d/%m/%Y} a {fim:%d/%m/%Y} · Canais: {', '.join(canais)} · "
    "Negócio e dados fictícios, criados para portfólio."
)

linha1 = st.columns(3)
linha2 = st.columns(3)
linha1[0].metric("Faturamento", m.reais(ind["faturamento"]))
linha1[1].metric("Pedidos", m.numero(ind["pedidos"]))
linha1[2].metric("Ticket médio", m.reais(ind["ticket_medio"], 2))
linha2[0].metric("Sobra após taxas e custos", m.reais(ind["lucro_bruto"]),
                 help="Faturamento menos taxas (iFood e cartão) e custo dos ingredientes. "
                      "Não inclui aluguel, salários e outras despesas fixas.")
linha2[1].metric("Conversas que viram pedido",
                 m.pct(ind["conversao"]) if pd.notna(ind["conversao"]) else "—",
                 help="Só WhatsApp e Instagram, onde o cliente conversa antes de comprar.")
linha2[2].metric("Nota no Google",
                 f"{m.numero(ind['nota_media'], 2)} ★" if pd.notna(ind["nota_media"]) else "—",
                 help=f"Média de {ind['n_avaliacoes']} avaliações no período.")

aba_vendas, aba_canais, aba_atend, aba_rep, aba_insights = st.tabs(
    ["📈 Vendas", "🛵 Canais", "💬 Atendimento", "⭐ Reputação", "💡 Insights e recomendações"]
)

# ---------------------------------------------------------------------------
# Aba 1 — Vendas
# ---------------------------------------------------------------------------
with aba_vendas:
    st.subheader("Como as vendas evoluem mês a mês")
    mensal = m.faturamento_mensal(f["pedidos"])
    fig = px.bar(mensal, x="mes", y="faturamento", color="canal",
                 color_discrete_map=COR_CANAL, category_orders={"canal": ORDEM_CANAIS},
                 labels={"mes": "", "faturamento": "Faturamento (R$)", "canal": "Canal"},
                 custom_data=["canal", "pedidos"])
    fig.update_traces(hovertemplate="<b>%{customdata[0]}</b><br>%{x|%m/%Y}<br>"
                                    "R$ %{y:,.0f}<br>%{customdata[1]} pedidos<extra></extra>",
                      marker_line_color="white", marker_line_width=2)
    fig.update_xaxes(dtick="M1", tickformat="%m/%y")
    mostrar(estilo(fig))
    st.caption("Os picos aparecem nas datas comemorativas: Natal (dez), Páscoa (mar/abr), "
               "Dia das Mães (mai) e Dia dos Namorados (jun). Janeiro e fevereiro são os meses mais fracos.")

    col_a, col_b = st.columns([1.15, 1])
    with col_a:
        st.subheader("Quando os pedidos chegam")
        calor = m.mapa_de_calor(f["pedidos"])
        fig = px.imshow(calor, color_continuous_scale=ESCALA_AZUL, aspect="auto",
                        labels=dict(x="Hora do dia", y="", color="Pedidos/dia"))
        fig.update_traces(hovertemplate="%{y}, %{x}h<br>%{z:.1f} pedidos em média<extra></extra>",
                          xgap=2, ygap=2)
        fig.update_xaxes(dtick=1, ticksuffix="h")
        fig = estilo(fig, 340)
        fig.update_yaxes(showgrid=False)
        mostrar(fig)
        st.caption("Média de pedidos por dia da semana e hora. Quanto mais escuro, mais movimento.")
    with col_b:
        st.subheader("Produtos que mais faturam")
        ranking = m.ranking_produtos(f["itens"]).head(8).sort_values("faturamento")
        fig = px.bar(ranking, x="faturamento", y="produto", orientation="h",
                     labels={"faturamento": "Faturamento (R$)", "produto": ""},
                     custom_data=["quantidade", "participacao"])
        fig.update_traces(marker_color=AZUL,
                          hovertemplate="<b>%{y}</b><br>R$ %{x:,.0f}<br>%{customdata[0]} unidades"
                                        "<br>%{customdata[1]:.0%} do faturamento<extra></extra>")
        mostrar(estilo(fig, 340))

# ---------------------------------------------------------------------------
# Aba 2 — Canais
# ---------------------------------------------------------------------------
with aba_canais:
    comp = m.comparativo_canais(f["pedidos"])
    st.subheader("De cada R$ 100 vendidos, quanto sobra para a confeitaria?")
    col_a, col_b = st.container(), st.container()  # um embaixo do outro: a tabela precisa de espaço
    with col_a:
        base = comp.set_index("canal").reindex([c for c in ORDEM_CANAIS if c in canais]).reset_index()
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
        fig.update_layout(barcornerradius=0)
        mostrar(estilo(fig))
    with col_b:
        # Tabela já formatada em português (vírgula nos centavos, ponto no milhar)
        tabela = pd.DataFrame({
            "Canal": comp["canal"],
            "Pedidos": comp["pedidos"].map(m.numero),
            "Ticket médio": comp["ticket_medio"].map(lambda v: m.reais(v, 2)),
            "Taxas pagas": comp["taxas"].map(m.reais),
            "Sobra a cada R$ 100": comp["sobra_a_cada_100"].map(lambda v: m.reais(v, 2)),
            "% dos pedidos": comp["participacao_pedidos"].map(m.pct),
            "% da sobra": comp["participacao_lucro"].map(m.pct),
        })
        st.dataframe(tabela, hide_index=True)
        st.caption("Taxas = comissão do iFood (estimada em 23%) + taxa de cartão. "
                   "No WhatsApp e no Instagram, a maior parte paga por Pix, sem taxa.")

    st.subheader("Qual canal traz cliente que volta?")
    recompra = m.recompra_por_canal(f["pedidos"])
    fig = px.bar(recompra, x="canal", y="taxa_recompra", color="canal",
                 color_discrete_map=COR_CANAL, category_orders={"canal": ORDEM_CANAIS},
                 labels={"canal": "Canal do primeiro pedido", "taxa_recompra": "Clientes que voltaram"},
                 custom_data=["clientes", "voltaram"], text="taxa_recompra")
    fig.update_traces(texttemplate="%{y:.0%}", textposition="outside",
                      hovertemplate="%{x}<br>%{customdata[1]} de %{customdata[0]} clientes voltaram<extra></extra>")
    fig.update_yaxes(tickformat=".0%", range=[0, max(0.6, recompra["taxa_recompra"].max() * 1.2)])
    fig = estilo(fig, 320)
    fig.update_layout(showlegend=False)
    mostrar(fig)

# ---------------------------------------------------------------------------
# Aba 3 — Atendimento
# ---------------------------------------------------------------------------
with aba_atend:
    if not canais_diretos:
        st.info("O atendimento é analisado só no WhatsApp e no Instagram. "
                "Inclua um desses canais no filtro para ver esta aba.")
    else:
        a = f["atendimentos"]
        st.subheader("Quanto mais a resposta demora, mais o cliente desiste")
        conv = m.conversao_por_tempo(a)
        fig = px.bar(conv, x="faixa_resposta", y="conversao", text="conversao",
                     labels={"faixa_resposta": "Tempo até a primeira resposta",
                             "conversao": "Conversas que viraram pedido"},
                     custom_data=["conversas", "viraram_pedido"])
        fig.update_traces(marker_color=AZUL, texttemplate="%{y:.0%}", textposition="outside",
                          hovertemplate="%{x}<br>%{customdata[1]} de %{customdata[0]} "
                                        "conversas viraram pedido<extra></extra>")
        fig.update_yaxes(tickformat=".0%", range=[0, 0.85])
        mostrar(estilo(fig))

        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("Tempo de resposta ao longo do dia")
            por_hora = m.resposta_por_hora(a)
            fig = px.bar(por_hora, x="hora", y="mediana_min",
                         labels={"hora": "Hora em que a mensagem chegou", "mediana_min": "Minutos (mediana)"},
                         custom_data=["conversas"])
            fig.update_traces(marker_color=AZUL,
                              hovertemplate="%{x}h<br>Resposta típica: %{y:,.0f} min"
                                            "<br>%{customdata[0]} conversas<extra></extra>")
            fig.update_yaxes(type="log", title="Tempo típico de resposta",
                             tickvals=[5, 15, 30, 60, 180, 600, 1200],
                             ticktext=["5 min", "15 min", "30 min", "1 h", "3 h", "10 h", "20 h"])
            fig.update_xaxes(dtick=1, ticksuffix="h")
            mostrar(estilo(fig, 320))
            st.caption("A escala vertical cresce em saltos (5 min, 15 min, 1 h, 10 h) para caber tudo. "
                       "Depois das 19h, na maioria das vezes a resposta só sai na manhã seguinte.")
        with col_b:
            st.subheader("Dinheiro que ficou na mesa")
            perdas = m.vendas_perdidas(a, f["pedidos"])
            noite = m.conversas_noturnas(a)
            st.metric("Vendas perdidas por demora (estimativa)", m.reais(perdas["receita_perdida"]))
            st.metric("Pedidos que poderiam ter saído", m.numero(perdas["pedidos_perdidos"]))
            st.caption(
                f"**Como calculamos:** {m.numero(perdas['conversas_lentas'])} conversas esperaram mais de 1 hora "
                f"e só {m.pct(perdas['conv_lenta'])} viraram pedido. Quando a resposta sai em até 15 minutos, "
                f"{m.pct(perdas['conv_rapida'])} viram pedido. A diferença, multiplicada pelo ticket médio "
                "do WhatsApp/Instagram, é a estimativa."
            )
            if pd.notna(noite["pct_noite"]):
                st.caption(
                    f"**À noite:** {m.pct(noite['pct_noite'])} das conversas chegam depois das 19h e só "
                    f"{m.pct(noite['conv_noite'])} viram pedido (de dia: {m.pct(noite['conv_dia'])})."
                )

# ---------------------------------------------------------------------------
# Aba 4 — Reputação
# ---------------------------------------------------------------------------
with aba_rep:
    r = f["avaliacoes"]
    if r.empty:
        st.info("Não há avaliações para esse filtro.")
    else:
        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("Nota média no Google por mês")
            nm = m.nota_mensal(r)
            fig = px.line(nm, x="mes", y="nota_media", markers=True,
                          labels={"mes": "", "nota_media": "Nota média"}, custom_data=["avaliacoes"])
            fig.update_traces(line=dict(color=AZUL, width=2), marker=dict(size=8),
                              hovertemplate="%{x|%m/%Y}<br>Nota %{y:.2f}<br>"
                                            "%{customdata[0]} avaliações<extra></extra>")
            fig.update_yaxes(range=[3.8, 5])
            fig.update_xaxes(dtick="M1", tickformat="%m/%y")
            mostrar(estilo(fig, 320))
            st.caption("Repare nos meses de mais movimento: com a cozinha cheia, as entregas "
                       "atrasam e a nota tende a cair.")
        with col_b:
            st.subheader("Atraso na entrega derruba a nota")
            na = m.nota_por_atraso(r, f["pedidos"])
            fig = px.bar(na, x="faixa_atraso", y="nota_media", text="nota_media",
                         labels={"faixa_atraso": "Atraso na entrega", "nota_media": "Nota média"},
                         custom_data=["avaliacoes"])
            fig.update_traces(marker_color=AZUL, texttemplate="%{y:.2f}", textposition="outside",
                              hovertemplate="%{x}<br>Nota %{y:.2f}<br>%{customdata[0]} avaliações<extra></extra>")
            fig.update_yaxes(range=[0, 5.4])
            mostrar(estilo(fig, 320))

        col_c, col_d = st.columns(2)
        with col_c:
            st.subheader("Por que as notas baixas (1 a 3) acontecem")
            mot = m.motivos_negativos(r).sort_values("avaliacoes")
            fig = px.bar(mot, x="avaliacoes", y="motivo", orientation="h",
                         labels={"avaliacoes": "Avaliações", "motivo": ""}, custom_data=["participacao"])
            fig.update_traces(marker_color=AZUL,
                              hovertemplate="%{y}<br>%{x} avaliações (%{customdata[0]:.0%})<extra></extra>")
            mostrar(estilo(fig, 300))
        with col_d:
            st.subheader("A loja responde as avaliações?")
            respondidas = r["respondida_pela_loja"].mean()
            st.metric("Avaliações respondidas pela loja", m.pct(respondidas))
            st.caption("Responder avaliações, inclusive as boas, mostra cuidado para quem pesquisa "
                       "a loja no Google antes de comprar.")

# ---------------------------------------------------------------------------
# Aba 5 — Insights (os números mudam junto com os filtros)
# ---------------------------------------------------------------------------
with aba_insights:
    comp = m.comparativo_canais(f["pedidos"]).set_index("canal")
    ranking = m.ranking_produtos(f["itens"])
    calor = m.mapa_de_calor(f["pedidos"])
    dia_pico, hora_pico = calor.stack().idxmax()
    dia_pico = {"Seg": "segunda", "Ter": "terça", "Qua": "quarta", "Qui": "quinta",
                "Sex": "sexta", "Sáb": "sábado", "Dom": "domingo"}[dia_pico]

    st.subheader("O que os dados mostram")
    achados = [
        f"**O horário de pico é {dia_pico}, às {hora_pico}h.** É quando a cozinha precisa de reforço "
        "e quando mais mensagens chegam ao mesmo tempo.",
        f"**{ranking.iloc[0]['produto']} é o campeão de faturamento** "
        f"({m.pct(ranking.iloc[0]['participacao'])} do total). Os produtos de datas comemorativas "
        "fazem os meses de pico.",
    ]
    if "iFood" in comp.index and len(comp) > 1:
        outros = comp.drop(index="iFood")
        achados.append(
            f"**O iFood traz {m.pct(comp.loc['iFood', 'participacao_pedidos'])} dos pedidos, mas só "
            f"{m.pct(comp.loc['iFood', 'participacao_lucro'])} do que sobra.** A cada R$ 100 vendidos no app sobram "
            f"{m.reais(comp.loc['iFood', 'sobra_a_cada_100'], 2)}; nos canais diretos, cerca de "
            f"{m.reais(outros['lucro_bruto'].sum() / outros['faturamento'].sum() * 100, 2)}."
        )
    if canais_diretos:
        perdas = m.vendas_perdidas(f["atendimentos"], f["pedidos"])
        noite = m.conversas_noturnas(f["atendimentos"])
        achados.append(
            f"**A demora para responder custa caro:** respondendo em até 15 min, {m.pct(perdas['conv_rapida'])} "
            f"das conversas viram pedido; depois de 1 hora, só {m.pct(perdas['conv_lenta'])}. "
            f"Estimativa de vendas perdidas no período: **{m.reais(perdas['receita_perdida'])}**."
        )
        if pd.notna(noite["pct_noite"]):
            achados.append(
                f"**{m.pct(noite['pct_noite'])} das conversas chegam depois das 19h** e "
                "esperam horas por resposta: a maioria só é atendida no dia seguinte, quando o cliente já comprou em outro lugar."
            )
    if not f["avaliacoes"].empty:
        achados.append(
            f"**A nota no Google ({m.numero(ind['nota_media'], 2)}) cai quando a entrega atrasa**, "
            f"e só {m.pct(f['avaliacoes']['respondida_pela_loja'].mean())} das avaliações recebem resposta da loja."
        )
    for texto in achados:
        st.markdown(f"- {texto}")

    st.subheader("O que a confeitaria pode fazer")
    st.markdown(
        "1. **Atender fora do horário sem trabalhar fora do horário:** cardápio online com pedido "
        "pronto para o WhatsApp e mensagem automática à noite (\"recebemos seu pedido, confirmamos às 8h\").\n"
        "2. **Levar o cliente do iFood para o canal direto:** cartão na embalagem com cupom para o "
        "próximo pedido pelo WhatsApp. Cada pedido que migra deixa mais dinheiro na loja.\n"
        "3. **Planejar a produção pelos picos:** reforço de equipe às sextas e sábados à tarde e "
        "encomendas das datas comemorativas abertas com antecedência, para não atrasar entregas.\n"
        "4. **Cuidar da reputação:** responder todas as avaliações do Google e pedir avaliação "
        "aos clientes satisfeitos logo após a entrega."
    )
