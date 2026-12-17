"""
Gera dados/vendas.csv.gz: uma tabela compacta (uma linha por item vendido)
a partir dos CSVs originais da Olist. O dashboard lê só este arquivo,
por isso abre rápido.

Uso: python preparar_dados.py caminho/para/pasta_com_csvs_da_olist
"""
import sys
from pathlib import Path

import pandas as pd

origem = Path(sys.argv[1] if len(sys.argv) > 1 else "dados_originais")

pedidos = pd.read_csv(origem / "olist_orders_dataset.csv", parse_dates=[
    "order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"])
itens = pd.read_csv(origem / "olist_order_items_dataset.csv")
clientes = pd.read_csv(origem / "olist_customers_dataset.csv")
produtos = pd.read_csv(origem / "olist_products_dataset.csv")
pagamentos = pd.read_csv(origem / "olist_order_payments_dataset.csv")
avaliacoes = pd.read_csv(origem / "olist_order_reviews_dataset.csv", usecols=["order_id", "review_score"])

# Só pedidos entregues e com data de compra dentro dos meses completos
pedidos = pedidos[pedidos["order_status"] == "delivered"].dropna(subset=["order_delivered_customer_date"])
pedidos = pedidos[(pedidos["order_purchase_timestamp"] >= "2017-01-01") &
                  (pedidos["order_purchase_timestamp"] < "2018-09-01")]

pedidos["dias_entrega"] = (pedidos["order_delivered_customer_date"] - pedidos["order_purchase_timestamp"]).dt.days
pedidos["atrasou"] = pedidos["order_delivered_customer_date"] > pedidos["order_estimated_delivery_date"]

nota = avaliacoes.groupby("order_id")["review_score"].mean().rename("nota")
# forma de pagamento principal = a de maior valor no pedido
pag = (pagamentos.sort_values("payment_value", ascending=False)
       .drop_duplicates("order_id").set_index("order_id")["payment_type"]
       .map({"credit_card": "Cartão de crédito", "boleto": "Boleto",
             "voucher": "Voucher", "debit_card": "Cartão de débito"}).rename("pagamento"))

vendas = (itens.merge(pedidos, on="order_id")
          .merge(clientes[["customer_id", "customer_state"]], on="customer_id")
          .merge(produtos[["product_id", "product_category_name"]], on="product_id", how="left")
          .join(nota, on="order_id").join(pag, on="order_id"))

vendas["categoria"] = (vendas["product_category_name"].fillna("sem_categoria")
                       .str.replace("_", " ").str.capitalize())

final = vendas.rename(columns={
    "order_id": "pedido", "order_purchase_timestamp": "data_compra",
    "customer_state": "estado", "price": "preco", "freight_value": "frete",
})[["pedido", "data_compra", "estado", "categoria", "preco", "frete",
    "dias_entrega", "atrasou", "nota", "pagamento"]]

final["data_compra"] = final["data_compra"].dt.date
Path("dados").mkdir(exist_ok=True)
final.to_csv("dados/vendas.csv.gz", index=False, compression="gzip")
print(f"{len(final):,} itens salvos em dados/vendas.csv.gz")
