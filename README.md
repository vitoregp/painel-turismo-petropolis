# Painel do Turismo de Petrópolis

Dashboard interativo (Streamlit + Plotly) com os dados extraídos dos relatórios anuais
**Desempenho do Turismo de Petrópolis** (2015–2025), do Observatório Regional do Turismo de Petrópolis.
Projeto de Conclusão de Curso — Tecnólogo em Ciência de Dados e Business Intelligence, UCP, 2026.

Acesse: https://painel-turismo-petropolis.streamlit.app

## O que tem no painel

| Página | Conteúdo |
|---|---|
| **Panorama** | Indicadores do ano (com variação sobre o ano anterior), visitação nos 6 atrativos-âncora, ocupação hoteleira, turistas nos CITs e ranking de atrativos |
| **Atrativos turísticos** | Evolução anual (escala linear, log ou índice 2019 = 100), sazonalidade, mapa de calor mensal, ranking e variação anual |
| **Hospedagem** | Ocupação hoteleira nos finais de semana e feriados, mês a mês e por distrito; capacidade (leitos, UHs, MHs) por tipo e por região |
| **Procedência dos turistas** | Nacionais × internacionais, ranking e evolução por estado e por país |
| **Atendimento ao turista** | Disque Turismo (0800 e WhatsApp), passaporte da Estrada Real, turismo pedagógico |
| **Sobre os dados** | Fonte, tratamento, cuidados de leitura, dicionário e download de todos os CSVs |

Todo gráfico tem a versão em tabela logo abaixo, com botão para baixar o CSV (formato do Excel em português).

## Estrutura

```
painel-turismo-petropolis/
├── app.py ← ponto de entrada (navegação)
├── paginas/ ← uma página por arquivo
├── lib/
│ ├── dados.py ← leitura dos CSVs (com cache)
│ └── estilo.py ← cores, formatação pt-BR e funções de gráfico
├── data/ ← CSVs limpos usados pelo app
├── scripts/
│ ├── preparar_dados.py ← gera data/ a partir da pasta datasets (o notebook de ETL usa o mesmo script)
│ └── teste_daltonismo.py ← simulação da paleta para daltonismo (resultados em scripts/resultados_*.csv)
├── .streamlit/config.toml ← tema
└── requirements.txt
```

## Rodar no seu computador

Requer Python 3.10 a 3.12.

```bash
git clone https://github.com/vitoregp/painel-turismo-petropolis.git
cd painel-turismo-petropolis
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

O painel abre em `http://localhost:8501`.

## De onde vêm os dados

Os CSVs de `data/` são a camada ouro gerada pelo ETL do repositório
[etl-turismo-petropolis](https://github.com/vitoregp/etl-turismo-petropolis) (notebook do Google Colab), que
extrai as tabelas dos 11 relatórios em PDF, confere e registra em cada linha o relatório, a página e a tabela de
origem (`fonte_relatorio`, `fonte_pagina`, `fonte_tabela`). O notebook pode enviar a base atualizada para esta
pasta, e o Streamlit Cloud republica o painel sozinho.

## Acessibilidade das cores

A paleta categórica foi testada por simulação de protanopia, deuteranopia e tritanopia (matrizes de Machado,
Oliveira e Fernandes, 2009) com a diferença de cor CIEDE2000: `python scripts/teste_daltonismo.py`. Nenhum par de
cores fica abaixo de ΔE00 = 5 nas três simulações; os pares mais próximos (entre 8 e 10) e o contraste de cada cor
com o fundo ficam em `scripts/resultados_daltonismo.csv` e `scripts/resultados_contraste.csv`. O painel não depende
só da cor: as linhas têm rótulo direto ou legenda e todo gráfico tem a tabela correspondente.

## Licenças

- Código: MIT (`LICENSE`).
- Dados em `data/`: Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), `LICENSE-DADOS.md`.

## Uso de inteligência artificial

O código e a documentação foram desenvolvidos com apoio do Claude (Anthropic), sob orientação e revisão do autor.
