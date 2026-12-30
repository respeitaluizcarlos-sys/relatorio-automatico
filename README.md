# Relatório automático de vendas

Script em Python e SQL que gera um relatório mensal de vendas da Olist: pedidos, faturamento, ticket médio, atrasos e categorias principais.

## Como executar
1. Crie o banco `olist.db` com o projeto `vendas-analytics` e copie para a pasta `data/`.
2. Rode, informando o mês:

```
python src/relatorio.py 2017-11
```

Os relatórios ficam na pasta `relatorios/`.