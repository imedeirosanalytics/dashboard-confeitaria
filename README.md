# Dashboard de Vendas e Atendimento — Confeitaria Delivery

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-dados-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-gráficos-3F4F75?logo=plotly&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?logo=streamlit&logoColor=white)

> **🔗 Acesse o dashboard ao vivo:** [doce-lume-dashboard.streamlit.app](https://doce-lume-dashboard.streamlit.app)

Painel interativo que mostra a uma confeitaria de delivery **onde ela ganha dinheiro, onde perde vendas e o que fazer a respeito**. Ele cruza pedidos, conversas no WhatsApp e no Instagram, taxas do iFood e avaliações no Google, **segmenta os clientes** e **prevê as vendas do Natal**.

![Visão geral do dashboard](imagens/visao-geral.png)

> ⚠️ A **Doce Lume Confeitaria** é um negócio **fictício**, e todos os dados foram criados para este projeto. Nenhum dado real de cliente foi usado.

---

## Por que fiz este projeto

Pequenos negócios que vendem pelo WhatsApp e por aplicativos costumam ter dados espalhados: pedidos em um lugar, conversas em outro e avaliações no Google. O dono sente que "está vendendo bem", mas não sabe **quanto realmente sobra**, **quantos clientes desistem antes de comprar** nem **por que a nota caiu**.

Fiz este projeto para mostrar como transformo esses dados soltos em respostas práticas, do tipo que o dono do negócio consegue usar na segunda-feira de manhã. Ele faz parte do meu portfólio em análise de dados e desenvolvimento.

## O problema de negócio

A Doce Lume vende cerca de **R$ 53 mil por mês** por três canais (WhatsApp, Instagram e iFood). A dona atende as mensagens sozinha, entre uma fornada e outra. Ela tem cinco dúvidas:

1. **Quando e o que eu mais vendo?** Para planejar a produção e a equipe.
2. **Qual canal dá mais lucro?** O iFood traz muitos pedidos, mas cobra comissão.
3. **Estou perdendo clientes por demorar a responder?**
4. **O que está derrubando a minha nota no Google?**
5. **Quem são meus melhores clientes, e quanto vou vender no Natal?**

## A solução

Um dashboard em **Python + Streamlit**, com identidade visual própria, filtros de período e de canal e sete abas:

| Aba | O que responde |
| --- | --- |
| 📋 **Resumo** | Os 3 problemas que mais pesam no caixa, o tamanho de cada um em reais e o que fazer. É a tela para o dono do negócio |
| 📈 **Vendas** | Faturamento mês a mês por canal, horários de pico (mapa de calor dia × hora) e produtos campeões |
| 🛵 **Canais** | Quanto sobra a cada R$ 100 vendidos em cada canal, depois das taxas e do custo dos produtos, e qual canal traz cliente que volta |
| 💬 **Atendimento** | Como o tempo de resposta afeta a chance de a conversa virar pedido e quanto dinheiro ficou na mesa |
| ⭐ **Reputação** | Nota no Google ao longo dos meses, o efeito dos atrasos na nota e os motivos das notas baixas |
| 👥 **Clientes** | Segmentação RFM: 6 grupos de clientes (Campeões, Fiéis, Em risco…), quanto cada grupo fatura e a ação certa para cada um |
| 🔮 **Previsão** | Pedidos e faturamento previstos para dezembro e janeiro, com faixa de incerteza, teste contra o passado e efeito de cada data comemorativa |

Os indicadores do topo mostram a variação do último mês e um minigráfico da tendência. Todos os números, inclusive os do Resumo, mudam junto com os filtros.

## O que estamos analisando

São 12 meses de operação (dez/2025 a nov/2026) em 5 tabelas que se conectam pelo número do pedido:

| Tabela | Linhas | Conteúdo |
| --- | ---: | --- |
| `pedidos.csv` | 5.757 | Data, canal, cliente, bairro, valor, taxas, tempo de resposta e atraso |
| `itens_pedido.csv` | 8.550 | Produtos e quantidades de cada pedido |
| `produtos.csv` | 14 | Cardápio com preço e custo |
| `atendimentos.csv` | 8.666 | Conversas no WhatsApp/Instagram: tempo de resposta e se virou pedido |
| `avaliacoes.csv` | 537 | Nota, motivo e se a loja respondeu |

**Principais indicadores:** faturamento, ticket médio, sobra após taxas e custos, taxa de conversão das conversas, tempo de resposta, taxa de recompra e nota média.

📄 Detalhes de cada coluna: [dicionário de dados](docs/dicionario-de-dados.md).

## Principais insights

| | Achado | Número |
| --- | --- | --- |
| 💬 | **Responder rápido vende mais.** Com resposta em até 5 minutos, 68% das conversas viram pedido. Depois de 3 horas, só 12%. | 68% → 12% |
| 💸 | **A demora custa caro.** Se as conversas que esperaram mais de 1 hora tivessem a conversão das respondidas em até 15 min, seriam cerca de 1.015 pedidos a mais no ano. | ≈ R$ 132 mil |
| 🌙 | **A noite é um buraco.** 16% das conversas chegam depois das 19h. Só 16% delas viram pedido (de dia, 47%), porque 64% só recebem resposta no dia seguinte. | 16% x 47% |
| 🛵 | **O iFood vende muito e deixa pouco.** Ele traz 37% dos pedidos, mas só 17% do que sobra. A cada R$ 100 vendidos no app sobram R$ 38,68; no WhatsApp, R$ 62,73. | R$ 38 x R$ 63 |
| 🔁 | **Cliente direto volta mais.** Voltaram a comprar 45% de quem começou pelo WhatsApp e 51% de quem começou pelo Instagram, contra 20% de quem veio do iFood. | 45–51% x 20% |
| 📅 | **O pico é sábado às 17h**, e os meses mais fortes são os do Dia das Mães, do Natal e do Dia dos Namorados. O cento de brigadeiro é o campeão de faturamento (20% do total). | Sáb, 17h |
| 👥 | **Clientes valiosos estão sumindo.** 226 clientes que compravam em média 3,8 vezes estão há cerca de 195 dias sem voltar. Eles somam 17% do faturamento. Os Campeões compram 76% pelo WhatsApp; os Perdidos, 57% pelo iFood. | 226 clientes |
| 🎄 | **Natal 2026: preparar produção.** A previsão é de cerca de 305 pedidos entre 14 e 24/12 (+16% sobre 2025), com pico em 19/12 e cerca de 100 panetones. Para dezembro inteiro: cerca de 679 pedidos e R$ 76 mil. | +16% |
| ⭐ | **Atraso derruba a nota.** Pedidos entregues no horário têm nota 4,58; com 15 a 30 min de atraso, 4,12. Atraso e demora para responder são metade das notas baixas, e só 31% das avaliações recebem resposta da loja. | 4,58 → 4,12 |

## Recomendações para o negócio

1. **Atender fora do horário sem trabalhar fora do horário:** cardápio online com pedido pronto para o WhatsApp e mensagem automática à noite ("recebemos seu pedido, confirmamos às 8h").
2. **Levar o cliente do iFood para o canal direto:** cartão na embalagem com cupom para o próximo pedido pelo WhatsApp. Cada pedido que migra deixa mais dinheiro na loja.
3. **Planejar a produção pelos picos:** reforço às sextas e sábados à tarde, e encomendas das datas comemorativas abertas com antecedência para não atrasar entregas.
4. **Reconquistar os clientes em risco:** mensagem pessoal no WhatsApp com uma oferta para os 226 clientes frequentes que sumiram.
5. **Cuidar da reputação:** responder todas as avaliações e pedir avaliação aos clientes satisfeitos logo após a entrega.

## Técnicas de ciência de dados

- **Segmentação RFM:** cada cliente recebe nota de 1 a 5 em Recência (dias desde a última compra) e Frequência (número de pedidos), com faixas fixas e fáceis de explicar. A combinação define o grupo e a ação.
- **Previsão por decomposição:** pedidos do dia = tendência × efeito do dia da semana × efeito do mês × efeito da data comemorativa. Cada efeito é aprendido com os 12 meses de histórico. A faixa de incerteza (80%) vem da variação real em torno do previsto.
- **Validação (backtest):** o modelo foi treinado sem as últimas 8 semanas e comparado com o que aconteceu de verdade. Errou em média **10% por semana**.

Tudo foi feito com pandas e numpy, sem caixa-preta, para que cada número possa ser explicado ao cliente.

## Prints

| Clientes (RFM) | Previsão |
| --- | --- |
| ![Aba Clientes](imagens/clientes.png) | ![Aba Previsão](imagens/previsao.png) |

| Canais | Atendimento |
| --- | --- |
| ![Aba Canais](imagens/canais.png) | ![Aba Atendimento](imagens/atendimento.png) |

| Reputação | |
| --- | --- |
| ![Aba Reputação](imagens/reputacao.png) | |

## Ferramentas

- **Python**, **pandas** e **numpy**: geração dos dados, indicadores, segmentação e previsão
- **Plotly**: gráficos interativos (passe o mouse para ver os detalhes)
- **Streamlit**: o dashboard e a publicação gratuita na web
- **Git e GitHub**: versionamento e portfólio

## Como rodar no seu computador

```bash
# 1. Baixe o projeto
git clone https://github.com/imedeirosanalytics/dashboard-confeitaria.git
cd dashboard-confeitaria

# 2. Instale as bibliotecas
pip install -r requirements.txt

# 3. (Opcional) Gere os dados de novo. Os CSVs já vêm prontos na pasta dados/
python src/gerar_dados.py

# 4. Abra o dashboard
streamlit run app.py
```

O dashboard abre no navegador em `http://localhost:8501`.

**No Windows, sem digitar comandos:** com o Python instalado, dê dois cliques em `abrir_dashboard.bat`. Ele instala as bibliotecas e abre o dashboard no navegador.

## Estrutura do projeto

```
dashboard-confeitaria/
├── app.py                  # O dashboard (parte visual)
├── abrir_dashboard.bat     # Atalho para abrir no Windows com dois cliques
├── src/
│   ├── gerar_dados.py      # Cria a base fictícia com padrões realistas
│   ├── metricas.py         # Indicadores (separados da parte visual)
│   └── analises.py         # Segmentação RFM e previsão de vendas
├── dados/                  # 5 arquivos CSV
├── docs/
│   └── dicionario-de-dados.md
├── imagens/                # Prints usados neste README
├── .streamlit/config.toml  # Cores do dashboard
└── requirements.txt        # Bibliotecas necessárias
```

## Limitações

- Os dados são fictícios. Os padrões foram inspirados em como pequenos negócios de delivery funcionam, mas os números não representam uma empresa real.
- A comissão do iFood foi estimada em 23% (plano com entrega). O valor real varia conforme o plano.
- "Vendas perdidas" é uma **estimativa**: supõe que as conversas lentas converteriam como as rápidas. Serve para dimensionar o problema, não como valor exato.
- A previsão usa só 1 ano de histórico: cada data comemorativa foi vista uma única vez. Com mais anos, ela fica mais precisa.
- "Sobra após taxas e custos" desconta ingredientes, embalagem e taxas, mas não aluguel, salários e outras despesas fixas.

## Autora

**Isabela Medeiros de Araujo** · Análise de dados com Power BI e Python · Belo Horizonte · Remoto

💼 [LinkedIn](https://www.linkedin.com/in/isabela-medeiros-de-araujo) · 📂 [Outros projetos](https://github.com/imedeirosanalytics)
