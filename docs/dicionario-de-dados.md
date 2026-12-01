# Dicionário de dados

Todos os dados são **fictícios**, gerados pelo script `src/gerar_dados.py` (semente fixa 42, então os números saem sempre iguais). Período: **01/12/2025 a 30/11/2026**.

## `pedidos.csv` — um pedido por linha (5.757 linhas)

| Coluna | Descrição |
| --- | --- |
| `id_pedido` | Número do pedido |
| `data_hora` | Quando o pedido foi feito |
| `canal` | WhatsApp, Instagram ou iFood |
| `id_cliente` | Código do cliente (anônimo) |
| `bairro` | Bairro de entrega em Belo Horizonte |
| `forma_pagamento` | Pix, Cartão ou iFood (online) |
| `valor_bruto` | Valor total dos produtos, em R$ |
| `taxa_plataforma` | Comissão do iFood (23% do valor, estimativa) |
| `taxa_pagamento` | Taxa de cartão (3,2%); Pix não tem taxa |
| `tempo_resposta_min` | Minutos até a loja responder a primeira mensagem (vazio no iFood) |
| `atraso_entrega_min` | Minutos de atraso em relação ao horário combinado (0 = no horário) |

## `itens_pedido.csv` — os produtos de cada pedido (8.550 linhas)

| Coluna | Descrição |
| --- | --- |
| `id_pedido` | Liga o item ao pedido |
| `produto` | Nome do produto |
| `quantidade` | Unidades compradas |
| `preco_unitario` | Preço de venda, em R$ |

## `produtos.csv` — cardápio (14 produtos)

| Coluna | Descrição |
| --- | --- |
| `produto` | Nome do produto |
| `categoria` | Bolos, Tortas, Docinhos, Individuais ou Sazonais |
| `preco` | Preço de venda, em R$ |
| `custo` | Custo de ingredientes e embalagem, em R$ |

## `atendimentos.csv` — conversas no WhatsApp e no Instagram (8.666 linhas)

| Coluna | Descrição |
| --- | --- |
| `id_atendimento` | Número da conversa |
| `data_hora` | Quando o cliente mandou a primeira mensagem |
| `canal` | WhatsApp ou Instagram |
| `tempo_resposta_min` | Minutos até a loja responder |
| `virou_pedido` | `True` se a conversa terminou em pedido |
| `id_pedido` | Pedido gerado pela conversa (vazio se não virou pedido) |

## `avaliacoes.csv` — avaliações no Google (537 linhas)

| Coluna | Descrição |
| --- | --- |
| `data` | Data da avaliação |
| `id_pedido` | Pedido avaliado |
| `nota` | De 1 a 5 estrelas |
| `motivo_principal` | O assunto principal do comentário |
| `respondida_pela_loja` | `True` se a loja respondeu a avaliação |

## Padrões colocados nos dados (para o dashboard encontrar)

- Mais pedidos nas sextas e nos fins de semana, e picos no Natal, na Páscoa, no Dia das Mães e no Dia dos Namorados.
- A dona atende sozinha: nos horários de produção e depois das 19h, a resposta demora.
- Quanto mais a resposta demora, menor a chance de a conversa virar pedido.
- Clientes do WhatsApp e do Instagram voltam mais do que os do iFood.
- A nota no Google cai quando a entrega atrasa ou a resposta demora.
