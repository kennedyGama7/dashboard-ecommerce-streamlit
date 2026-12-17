"""
Dashboard de vendas de e-commerce brasileiro (dados públicos da Olist).

Rodar no computador:   streamlit run app.py
"""
import pandas as pd
import plotly.express as px
import streamlit as st

import metricas

st.set_page_config(page_title="Dashboard E-commerce Brasil", page_icon="🛒", layout="wide")

AZUL, LARANJA = "#2563eb", "#ea580c"


@st.cache_data  # lê o arquivo uma vez só e guarda na memória (deixa o app rápido)
def carregar_dados() -> pd.DataFrame:
    return pd.read_csv("dados/vendas.csv.gz", parse_dates=["data_compra"])


def reais(valor: float) -> str:
    """1234567.8 -> 'R$ 1.234.567,80' (formato brasileiro)."""
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def reais_curto(valor: float) -> str:
    """13179777.95 -> 'R$ 13,2 mi' (para caber no cartão)."""
    if valor >= 1_000_000:
        return f"R$ {valor / 1_000_000:.1f} mi".replace(".", ",")
    if valor >= 1_000:
        return f"R$ {valor / 1_000:.1f} mil".replace(".", ",")
    return reais(valor)


vendas = carregar_dados()

# ------------------------------------------------------------------ filtros
st.sidebar.header("Filtros")
data_min, data_max = vendas["data_compra"].min().date(), vendas["data_compra"].max().date()
periodo = st.sidebar.date_input("Período", (data_min, data_max), min_value=data_min,
                                max_value=data_max, format="DD/MM/YYYY")
estados = st.sidebar.multiselect("Estados", sorted(vendas["estado"].unique()), placeholder="Todos")
categorias = st.sidebar.multiselect("Categorias", sorted(vendas["categoria"].unique()), placeholder="Todas")
st.sidebar.caption("Dados: Olist (Kaggle), 2017–2018. Pedidos entregues.")

inicio, fim = (periodo if isinstance(periodo, tuple) and len(periodo) == 2 else (data_min, data_max))
filtrado = metricas.filtrar(vendas, inicio, fim, estados, categorias)

# ------------------------------------------------------------------ topo
st.title("🛒 Dashboard de E-commerce Brasileiro")
st.caption("Vendas, entregas e satisfação de ~96 mil pedidos reais de um marketplace brasileiro.")

if filtrado.empty:
    st.warning("Nenhum pedido com esses filtros. Tente ampliar o período ou tirar algum filtro.")
    st.stop()

kpi = metricas.indicadores(filtrado)
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Pedidos", f"{kpi['pedidos']:,}".replace(",", "."))
c2.metric("Receita (produtos)", reais_curto(kpi["receita"]))
c3.metric("Ticket médio", reais(kpi["ticket_medio"]))
c4.metric("Nota média (1 a 5)", f"{kpi['nota_media']:.2f}".replace(".", ","))
c5.metric("Entregas atrasadas", f"{kpi['pct_atraso']:.1%}".replace(".", ","))

# ------------------------------------------------------------------ gráficos
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Pedidos por mês")
    mensal = metricas.vendas_por_mes(filtrado)
    fig = px.line(mensal, x="mes", y="pedidos", markers=True, color_discrete_sequence=[AZUL])
    fig.update_layout(xaxis_title=None, yaxis_title="pedidos", margin=dict(t=10))
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    st.subheader("Nota do cliente × tempo de entrega")
    notas = metricas.nota_por_tempo_entrega(filtrado)
    fig = px.bar(notas, x="faixa", y="nota_media", text_auto=".2f",
                 color="nota_media", color_continuous_scale=["#dc2626", "#f59e0b", AZUL], range_color=[2, 4.5])
    fig.update_layout(xaxis_title="dias até a entrega", yaxis_title="nota média",
                      yaxis_range=[0, 5], coloraxis_showscale=False, margin=dict(t=10))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Quanto mais a entrega demora, pior a avaliação.")

col_c, col_d = st.columns(2)

with col_c:
    st.subheader("Categorias que mais faturam")
    top = metricas.top_categorias(filtrado).sort_values("receita")
    fig = px.bar(top, x="receita", y="categoria", orientation="h", color_discrete_sequence=[AZUL])
    fig.update_layout(xaxis_title="receita (R$)", yaxis_title=None, margin=dict(t=10))
    st.plotly_chart(fig, use_container_width=True)

with col_d:
    st.subheader("Pedidos e prazo por estado")
    estados_df = metricas.resumo_por_estado(filtrado).head(15)
    fig = px.bar(estados_df, x="estado", y="pedidos", color="dias_entrega",
                 color_continuous_scale=[AZUL, LARANJA, "#dc2626"],
                 labels={"dias_entrega": "dias (mediana)"})
    fig.update_layout(xaxis_title=None, margin=dict(t=10))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("A cor mostra quantos dias a entrega leva: estados mais distantes esperam mais.")

with st.expander("Ver dados filtrados"):
    st.dataframe(filtrado.head(1000), use_container_width=True)
