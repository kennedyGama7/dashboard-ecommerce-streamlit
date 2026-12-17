# 📊 Dashboard de E-commerce Brasileiro (Streamlit)

Dashboard **interativo** em Python para acompanhar vendas, entregas e satisfação de **~96 mil pedidos reais** de um marketplace brasileiro (dados públicos da Olist, 2017–2018).

[![Abrir no Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dashboard-olist-kennedygama7.streamlit.app/)

🔗 **Veja funcionando:** https://dashboard-olist-kennedygama7.streamlit.app/

![Dashboard](imagens/dashboard.png)

## 🎯 Para que serve

Um gestor de e-commerce precisa responder rápido perguntas como *"como foram as vendas no Nordeste no 2º semestre?"* ou *"a demora na entrega está prejudicando a nota dos clientes?"*. Com os **filtros de período, estado e categoria**, todos os números e gráficos se atualizam na hora.

## ✨ O que tem no painel

| Bloco | O que mostra |
|---|---|
| **Indicadores (KPIs)** | Pedidos, receita, ticket médio, nota média e % de entregas atrasadas |
| **Pedidos por mês** | Tendência e sazonalidade (pico na Black Friday) |
| **Nota × tempo de entrega** | A nota cai de **4,40** (até 7 dias) para **2,15** (mais de 30 dias) |
| **Categorias que mais faturam** | Top 10 em receita |
| **Pedidos e prazo por estado** | Volume de pedidos e dias de entrega (mediana) por UF |
| **Tabela de dados** | Os registros filtrados, para conferência |

## 🧰 Tecnologias

`Python` · `Streamlit` (interface web) · `Pandas` (cálculos) · `Plotly` (gráficos interativos) · `pytest` (testes)

## 🏗️ Como o código está organizado

```
├── app.py              # tela: filtros, indicadores e gráficos (Streamlit + Plotly)
├── metricas.py         # cálculos (KPIs, agregações), separados da tela para poder testar
├── preparar_dados.py   # junta os 6 CSVs originais numa tabela compacta (dados/vendas.csv.gz)
├── dados/vendas.csv.gz # ~110 mil itens vendidos, 3,4 MB
└── tests/              # testes automatizados dos cálculos
```

**Decisões técnicas**
- **Cálculos separados da interface** (`metricas.py`), o que permite testar cada número sem abrir o navegador.
- **Contagem por pedido, não por item:** um pedido pode ter vários itens. Os testes garantem que o pedido não é contado duas vezes.
- **Dados pré-processados e cache** (`@st.cache_data`): o app lê um arquivo de 3,4 MB uma única vez e abre rápido.

## ▶️ Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

O navegador abre em `http://localhost:8501`.

## ✅ Testes

```bash
pytest
```

```text
7 passed
```

## 📚 Dados

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle, licença CC BY-NC-SA 4.0). Para gerar o `vendas.csv.gz` a partir dos CSVs originais: `python preparar_dados.py pasta_dos_csvs`.

Análise exploratória completa destes dados: [analise-ecommerce-brasil](https://github.com/kennedyGama7/analise-ecommerce-brasil).

---

Feito por **[João Kennedy Gama](https://www.linkedin.com/in/jo%C3%A3o-kennedy-gama/)**
