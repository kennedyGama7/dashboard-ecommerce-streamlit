"""
Cálculos do dashboard, separados da tela.

Por que separar? Assim cada cálculo pode ser testado sozinho (pasta tests/),
sem precisar abrir o Streamlit.

A tabela de entrada tem uma linha por ITEM vendido. Um pedido pode ter
vários itens, por isso contamos pedidos com nunique() e não com len().
"""
import pandas as pd


def filtrar(vendas: pd.DataFrame, inicio=None, fim=None, estados=None, categorias=None) -> pd.DataFrame:
    """Aplica os filtros escolhidos na barra lateral. Filtro vazio = não filtra."""
    filtrado = vendas
    if inicio is not None:
        filtrado = filtrado[filtrado["data_compra"] >= pd.Timestamp(inicio)]
    if fim is not None:
        filtrado = filtrado[filtrado["data_compra"] <= pd.Timestamp(fim)]
    if estados:
        filtrado = filtrado[filtrado["estado"].isin(estados)]
    if categorias:
        filtrado = filtrado[filtrado["categoria"].isin(categorias)]
    return filtrado


def indicadores(vendas: pd.DataFrame) -> dict:
    """Números do topo do dashboard (os "KPIs")."""
    if vendas.empty:
        return {"pedidos": 0, "receita": 0.0, "ticket_medio": 0.0, "nota_media": 0.0, "pct_atraso": 0.0}

    # Dados por pedido (e não por item), para não contar o mesmo pedido duas vezes
    por_pedido = vendas.groupby("pedido").agg(
        valor=("preco", "sum"), nota=("nota", "first"), atrasou=("atrasou", "first"))

    return {
        "pedidos": int(len(por_pedido)),
        "receita": float(por_pedido["valor"].sum()),
        "ticket_medio": float(por_pedido["valor"].mean()),
        "nota_media": float(por_pedido["nota"].mean()),
        "pct_atraso": float(por_pedido["atrasou"].mean()),
    }


def vendas_por_mes(vendas: pd.DataFrame) -> pd.DataFrame:
    """Pedidos e receita de cada mês."""
    mes = vendas["data_compra"].dt.to_period("M").dt.to_timestamp()
    return (vendas.assign(mes=mes)
            .groupby("mes")
            .agg(pedidos=("pedido", "nunique"), receita=("preco", "sum"))
            .reset_index())


def top_categorias(vendas: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """As n categorias que mais faturaram."""
    return (vendas.groupby("categoria")["preco"].sum()
            .nlargest(n).rename("receita").reset_index())


def resumo_por_estado(vendas: pd.DataFrame) -> pd.DataFrame:
    """Pedidos e tempo mediano de entrega por estado."""
    por_pedido = vendas.drop_duplicates("pedido")
    return (por_pedido.groupby("estado")
            .agg(pedidos=("pedido", "size"), dias_entrega=("dias_entrega", "median"))
            .reset_index()
            .sort_values("pedidos", ascending=False))


FAIXAS_DIAS = [-1, 7, 14, 21, 30, 10_000]
NOMES_FAIXAS = ["até 7", "8 a 14", "15 a 21", "22 a 30", "mais de 30"]


def nota_por_tempo_entrega(vendas: pd.DataFrame) -> pd.DataFrame:
    """Nota média do cliente em cada faixa de dias de entrega."""
    por_pedido = vendas.drop_duplicates("pedido").copy()
    por_pedido["faixa"] = pd.cut(por_pedido["dias_entrega"], FAIXAS_DIAS, labels=NOMES_FAIXAS)
    return (por_pedido.groupby("faixa", observed=False)["nota"].mean()
            .rename("nota_media").reset_index())
