import sqlite3
import sys
from pathlib import Path

con = sqlite3.connect("data/olist.db")

VENDAS = """
    SELECT COUNT(DISTINCT o.order_id), SUM(i.price)
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND strftime('%Y-%m', o.order_purchase_timestamp) = ?
"""

CATEGORIAS = """
    SELECT p.product_category_name, SUM(i.price) AS total
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    JOIN products p ON p.product_id = i.product_id
    WHERE o.order_status = 'delivered'
      AND strftime('%Y-%m', o.order_purchase_timestamp) = ?
      AND p.product_category_name IS NOT NULL
    GROUP BY p.product_category_name
    ORDER BY total DESC
    LIMIT 5
"""

ATRASOS = """
    SELECT 100.0 * AVG(
        date(order_delivered_customer_date) > date(order_estimated_delivery_date)
    )
    FROM orders
    WHERE order_status = 'delivered'
      AND strftime('%Y-%m', order_purchase_timestamp) = ?
"""


def reais(valor):
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


mes = sys.argv[1] if len(sys.argv) > 1 else "2018-08"
anterior = con.execute("SELECT strftime('%Y-%m', ?, '-1 month')", (mes + "-01",)).fetchone()[0]

pedidos, faturamento = con.execute(VENDAS, (mes,)).fetchone()
if not pedidos:
    sys.exit(f"Sem vendas no mes {mes}")

faturamento_anterior = con.execute(VENDAS, (anterior,)).fetchone()[1]
atrasos = con.execute(ATRASOS, (mes,)).fetchone()[0]

linhas = [
    f"# Relatório de vendas: {mes}",
    "",
    f"- Pedidos entregues: {pedidos}",
    f"- Faturamento: {reais(faturamento)}",
    f"- Ticket médio: {reais(faturamento / pedidos)}",
    f"- Pedidos com atraso: {atrasos:.1f}%",
]

if faturamento_anterior:
    variacao = (faturamento / faturamento_anterior - 1) * 100
    linhas.append(f"- Variação sobre {anterior}: {variacao:+.1f}%")

linhas += ["", "## Top 5 categorias", ""]
for posicao, (categoria, total) in enumerate(con.execute(CATEGORIAS, (mes,)), 1):
    linhas.append(f"{posicao}. {categoria}: {reais(total)}")

con.close()

Path("relatorios").mkdir(exist_ok=True)
saida = Path(f"relatorios/relatorio_{mes}.md")
saida.write_text("\n".join(linhas), encoding="utf-8")
print(f"Relatorio salvo em {saida}")