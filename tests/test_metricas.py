"""Testes dos cálculos do dashboard (rode com: pytest)."""
import pandas as pd
import pytest

import metricas


@pytest.fixture
def vendas():
    """Tabela pequena e conhecida: 3 pedidos, sendo que o pedido A tem 2 itens."""
    return pd.DataFrame({
        "pedido": ["A", "A", "B", "C"],
        "data_compra": pd.to_datetime(["2018-01-10", "2018-01-10", "2018-02-05", "2018-02-20"]),
        "estado": ["SP", "SP", "RJ", "SP"],
        "categoria": ["Beleza", "Esporte", "Beleza", "Esporte"],
        "preco": [100.0, 50.0, 200.0, 30.0],
        "frete": [10.0, 10.0, 20.0, 5.0],
        "dias_entrega": [5, 5, 25, 40],
        "atrasou": [False, False, True, True],
        "nota": [5.0, 5.0, 3.0, 1.0],
        "pagamento": ["Boleto", "Boleto", "Cartão de crédito", "Voucher"],
    })


def test_conta_pedidos_e_nao_itens(vendas):
    kpi = metricas.indicadores(vendas)
    assert kpi["pedidos"] == 3          # 4 itens, mas só 3 pedidos
    assert kpi["receita"] == 380.0
    assert kpi["ticket_medio"] == pytest.approx(380 / 3)


def test_nota_e_atraso_sao_por_pedido(vendas):
    kpi = metricas.indicadores(vendas)
    assert kpi["nota_media"] == pytest.approx((5 + 3 + 1) / 3)
    assert kpi["pct_atraso"] == pytest.approx(2 / 3)


def test_filtro_por_estado_e_periodo(vendas):
    resultado = metricas.filtrar(vendas, inicio="2018-02-01", estados=["SP"])
    assert list(resultado["pedido"]) == ["C"]


def test_filtro_vazio_nao_filtra(vendas):
    assert len(metricas.filtrar(vendas)) == len(vendas)


def test_indicadores_sem_dados_nao_quebra(vendas):
    assert metricas.indicadores(vendas.iloc[0:0])["pedidos"] == 0


def test_vendas_por_mes(vendas):
    mensal = metricas.vendas_por_mes(vendas)
    assert list(mensal["pedidos"]) == [1, 2]       # jan: A | fev: B e C
    assert list(mensal["receita"]) == [150.0, 230.0]


def test_nota_cai_com_entrega_demorada(vendas):
    notas = metricas.nota_por_tempo_entrega(vendas).set_index("faixa")["nota_media"]
    assert notas["até 7"] == 5.0
    assert notas["mais de 30"] == 1.0


def test_resumo_por_estado_conta_pedidos_e_mediana(vendas):
    resumo = metricas.resumo_por_estado(vendas)
    assert list(resumo["estado"]) == ["SP", "RJ"]   # SP tem mais pedidos, vem primeiro
    sp = resumo.set_index("estado").loc["SP"]
    assert sp["pedidos"] == 2                         # pedidos A e C (A tem 2 itens, conta 1 vez)
    assert sp["dias_entrega"] == 22.5                 # mediana de 5 e 40 dias
