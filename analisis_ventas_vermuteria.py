"""
Mini proyecto de analisis de ventas para una vermuteria.

El script consolida reportes Excel exportados desde el sistema de ventas,
calcula indicadores comerciales y genera archivos listos para portfolio:
CSV limpios, graficos PNG y un reporte ejecutivo en Markdown.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:  # Permite correr el pipeline aunque falte la libreria de graficos.
    plt = None


ARTICLE_MONTHS_BY_SUFFIX = {
    "": "2026-01",
    "1": "2026-02",
    "2": "2026-03",
}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("utf-8")
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )
    return df


def infer_article_month(path: Path) -> str:
    match = re.search(r"\((\d+)\)", path.stem)
    suffix = match.group(1) if match else ""
    return ARTICLE_MONTHS_BY_SUFFIX.get(suffix, "mes_sin_identificar")


def infer_detail_month(path: Path) -> str:
    match = re.search(r"\((\d{2})-(\d{2})-(\d{4})", path.stem)
    if not match:
        return "mes_sin_identificar"
    day, month, year = match.groups()
    return f"{year}-{month}"


def read_article_sales(data_dir: Path) -> pd.DataFrame:
    files = sorted(data_dir.glob("Ventas por art*.xlsx"))
    if not files:
        raise FileNotFoundError("No se encontraron archivos 'Ventas por articulos'.")

    frames = []
    for file_path in files:
        df = pd.read_excel(file_path, sheet_name="data", header=2)
        df = normalize_columns(df)
        df["mes"] = infer_article_month(file_path)
        df["archivo_origen"] = file_path.name
        frames.append(df)

    sales = pd.concat(frames, ignore_index=True)
    sales["unidades"] = pd.to_numeric(sales["unidades"], errors="coerce")
    sales["venta"] = pd.to_numeric(sales["venta"], errors="coerce")
    sales["precio_promedio_unitario"] = sales["venta"] / sales["unidades"].replace(0, pd.NA)
    return sales


def read_ticket_sales(data_dir: Path) -> pd.DataFrame:
    files = sorted(data_dir.glob("Ventas Detalladas_*.xlsx"))
    if not files:
        raise FileNotFoundError("No se encontraron archivos 'Ventas Detalladas'.")

    frames = []
    for file_path in files:
        df = pd.read_excel(file_path, sheet_name="data", header=3)
        df = normalize_columns(df)
        df["mes"] = infer_detail_month(file_path)
        df["archivo_origen"] = file_path.name
        frames.append(df)

    tickets = pd.concat(frames, ignore_index=True)
    tickets["fecha"] = pd.to_datetime(tickets["fecha"], format="%d-%m-%Y", errors="coerce")
    tickets["total"] = pd.to_numeric(tickets["total"], errors="coerce")
    tickets["cubiertos"] = pd.to_numeric(tickets["cubiertos"], errors="coerce")
    tickets["ticket_por_cubierto"] = tickets["total"] / tickets["cubiertos"].replace(0, pd.NA)
    tickets["dia_semana"] = tickets["fecha"].dt.day_name(locale=None)
    return tickets


def build_summaries(article_sales: pd.DataFrame, ticket_sales: pd.DataFrame) -> dict[str, pd.DataFrame]:
    monthly_articles = (
        article_sales.groupby("mes", as_index=False)
        .agg(
            venta_productos=("venta", "sum"),
            unidades=("unidades", "sum"),
            productos_distintos=("nombre", "nunique"),
        )
        .sort_values("mes")
    )
    monthly_articles["precio_promedio_unitario"] = (
        monthly_articles["venta_productos"] / monthly_articles["unidades"]
    )

    monthly_tickets = (
        ticket_sales.groupby("mes", as_index=False)
        .agg(
            venta_tickets=("total", "sum"),
            tickets=("comprobante", "nunique"),
            cubiertos=("cubiertos", "sum"),
        )
        .sort_values("mes")
    )
    monthly_tickets["ticket_promedio"] = monthly_tickets["venta_tickets"] / monthly_tickets["tickets"]
    monthly_tickets["venta_por_cubierto"] = monthly_tickets["venta_tickets"] / monthly_tickets["cubiertos"]

    product_ranking = (
        article_sales.groupby(["codigo", "nombre", "rubro"], as_index=False)
        .agg(venta_total=("venta", "sum"), unidades=("unidades", "sum"))
        .sort_values("venta_total", ascending=False)
    )
    product_ranking["precio_promedio"] = product_ranking["venta_total"] / product_ranking["unidades"]
    product_ranking["share_venta"] = product_ranking["venta_total"] / product_ranking["venta_total"].sum()

    category_sales = (
        article_sales.groupby("rubro", as_index=False)
        .agg(
            venta_total=("venta", "sum"),
            unidades=("unidades", "sum"),
            productos_distintos=("nombre", "nunique"),
        )
        .sort_values("venta_total", ascending=False)
    )
    category_sales["share_venta"] = category_sales["venta_total"] / category_sales["venta_total"].sum()

    quality_alerts = article_sales[
        (article_sales["rubro"].eq("Sin Rubro"))
        | (article_sales["nombre"].str.contains("Inex", case=False, na=False))
        | (article_sales["venta"] < 0)
        | (article_sales["unidades"] <= 0)
        | ((article_sales["venta"] == 0) & (article_sales["unidades"] > 0))
    ].copy()

    weekday_sales = (
        ticket_sales.groupby("dia_semana", as_index=False)
        .agg(venta_total=("total", "sum"), tickets=("comprobante", "nunique"))
        .sort_values("venta_total", ascending=False)
    )
    weekday_sales["ticket_promedio"] = weekday_sales["venta_total"] / weekday_sales["tickets"]

    return {
        "resumen_mensual_articulos": monthly_articles,
        "resumen_mensual_tickets": monthly_tickets,
        "ranking_productos": product_ranking,
        "ventas_por_rubro": category_sales,
        "alertas_calidad_datos": quality_alerts,
        "ventas_por_dia_semana": weekday_sales,
    }


def format_money(value: float) -> str:
    return f"${value:,.0f}".replace(",", ".")


def format_int(value: float) -> str:
    return f"{value:,.0f}".replace(",", ".")


def save_svg_line(data: pd.DataFrame, x_col: str, y_col: str, title: str, path: Path) -> None:
    width, height = 900, 500
    margin_left, margin_top, margin_right, margin_bottom = 90, 55, 40, 80
    plot_w = width - margin_left - margin_right
    plot_h = height - margin_top - margin_bottom
    values = data[y_col].astype(float).tolist()
    labels = data[x_col].astype(str).tolist()
    y_max = max(values) * 1.1 if values else 1
    x_step = plot_w / max(len(values) - 1, 1)

    points = []
    for idx, value in enumerate(values):
        x = margin_left + idx * x_step
        y = margin_top + plot_h - (value / y_max * plot_h)
        points.append((x, y))

    polyline = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    circles = "\n".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#0f766e" />' for x, y in points
    )
    x_labels = "\n".join(
        f'<text x="{x:.1f}" y="{height - 35}" text-anchor="middle" font-size="14">{label}</text>'
        for (x, _), label in zip(points, labels)
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="100%" height="100%" fill="#ffffff"/>
<text x="{margin_left}" y="32" font-family="Arial" font-size="24" font-weight="700" fill="#111827">{title}</text>
<line x1="{margin_left}" y1="{margin_top + plot_h}" x2="{width - margin_right}" y2="{margin_top + plot_h}" stroke="#d1d5db"/>
<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + plot_h}" stroke="#d1d5db"/>
<text x="18" y="{margin_top + 15}" font-family="Arial" font-size="13" fill="#4b5563">{format_money(y_max)}</text>
<text x="18" y="{margin_top + plot_h}" font-family="Arial" font-size="13" fill="#4b5563">$0</text>
<polyline points="{polyline}" fill="none" stroke="#0f766e" stroke-width="4"/>
{circles}
{x_labels}
</svg>
"""
    path.write_text(svg, encoding="utf-8")


def save_svg_barh(data: pd.DataFrame, label_col: str, value_col: str, title: str, path: Path, color: str) -> None:
    width = 1000
    row_h = 42
    margin_left, margin_top, margin_right = 285, 65, 170
    height = margin_top + row_h * len(data) + 40
    plot_w = width - margin_left - margin_right
    max_value = float(data[value_col].max()) if len(data) else 1

    rows = []
    for idx, row in data.reset_index(drop=True).iterrows():
        y = margin_top + idx * row_h
        value = float(row[value_col])
        bar_w = value / max_value * plot_w
        label = str(row[label_col])[:34]
        rows.append(
            f'<text x="20" y="{y + 23}" font-family="Arial" font-size="14" fill="#111827">{label}</text>'
            f'<rect x="{margin_left}" y="{y}" width="{bar_w:.1f}" height="26" rx="3" fill="{color}"/>'
            f'<text x="{margin_left + bar_w + 8:.1f}" y="{y + 19}" font-family="Arial" font-size="13" fill="#374151">{format_money(value)}</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="100%" height="100%" fill="#ffffff"/>
<text x="20" y="34" font-family="Arial" font-size="24" font-weight="700" fill="#111827">{title}</text>
{''.join(rows)}
</svg>
"""
    path.write_text(svg, encoding="utf-8")


def save_outputs(
    article_sales: pd.DataFrame,
    ticket_sales: pd.DataFrame,
    summaries: dict[str, pd.DataFrame],
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    article_sales.to_csv(output_dir / "ventas_articulos_consolidada.csv", index=False, encoding="utf-8-sig")
    ticket_sales.to_csv(output_dir / "ventas_tickets_consolidada.csv", index=False, encoding="utf-8-sig")
    for name, df in summaries.items():
        df.to_csv(output_dir / f"{name}.csv", index=False, encoding="utf-8-sig")

    monthly = summaries["resumen_mensual_tickets"]
    chart_files = []
    if plt is not None:
        categories = summaries["ventas_por_rubro"].head(8)
        products = summaries["ranking_productos"].head(10)

        plt.style.use("seaborn-v0_8-whitegrid")

        fig, ax = plt.subplots(figsize=(9, 5))
        ax.plot(monthly["mes"], monthly["venta_tickets"], marker="o", color="#0f766e", linewidth=2)
        ax.set_title("Evolucion mensual de ventas")
        ax.set_xlabel("Mes")
        ax.set_ylabel("Venta total")
        ax.yaxis.set_major_formatter(lambda x, _: format_money(x))
        fig.tight_layout()
        fig.savefig(output_dir / "grafico_evolucion_mensual.png", dpi=160)
        plt.close(fig)
        chart_files.append("grafico_evolucion_mensual.png")

        fig, ax = plt.subplots(figsize=(9, 5))
        ax.barh(categories["rubro"], categories["venta_total"], color="#2563eb")
        ax.invert_yaxis()
        ax.set_title("Ventas por rubro")
        ax.set_xlabel("Venta total")
        ax.xaxis.set_major_formatter(lambda x, _: format_money(x))
        fig.tight_layout()
        fig.savefig(output_dir / "grafico_ventas_por_rubro.png", dpi=160)
        plt.close(fig)
        chart_files.append("grafico_ventas_por_rubro.png")

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.barh(products["nombre"], products["venta_total"], color="#b45309")
        ax.invert_yaxis()
        ax.set_title("Top 10 productos por venta")
        ax.set_xlabel("Venta total")
        ax.xaxis.set_major_formatter(lambda x, _: format_money(x))
        fig.tight_layout()
        fig.savefig(output_dir / "grafico_top_productos.png", dpi=160)
        plt.close(fig)
        chart_files.append("grafico_top_productos.png")
    else:
        categories = summaries["ventas_por_rubro"].head(8)
        products = summaries["ranking_productos"].head(10)
        save_svg_line(monthly, "mes", "venta_tickets", "Evolucion mensual de ventas", output_dir / "grafico_evolucion_mensual.svg")
        save_svg_barh(categories, "rubro", "venta_total", "Ventas por rubro", output_dir / "grafico_ventas_por_rubro.svg", "#2563eb")
        save_svg_barh(products, "nombre", "venta_total", "Top 10 productos por venta", output_dir / "grafico_top_productos.svg", "#b45309")
        chart_files.extend(
            [
                "grafico_evolucion_mensual.svg",
                "grafico_ventas_por_rubro.svg",
                "grafico_top_productos.svg",
            ]
        )

    total_sales = ticket_sales["total"].sum()
    total_tickets = ticket_sales["comprobante"].nunique()
    total_covers = ticket_sales["cubiertos"].sum()
    avg_ticket = total_sales / total_tickets
    avg_cover = total_sales / total_covers
    top_category = summaries["ventas_por_rubro"].iloc[0]
    top_product = summaries["ranking_productos"].iloc[0]

    executive_summary = {
        "venta_total": float(total_sales),
        "tickets": int(total_tickets),
        "cubiertos": int(total_covers),
        "ticket_promedio": float(avg_ticket),
        "venta_por_cubierto": float(avg_cover),
        "rubro_lider": str(top_category["rubro"]),
        "producto_lider": str(top_product["nombre"]),
        "alertas_calidad": int(len(summaries["alertas_calidad_datos"])),
        "graficos_generados": chart_files,
    }
    (output_dir / "resumen_ejecutivo.json").write_text(
        json.dumps(executive_summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    report = f"""# Reporte ejecutivo - Ventas de vermuteria

Periodo analizado: enero a marzo de 2026.

## Indicadores principales

- Venta total: {format_money(total_sales)}
- Tickets analizados: {format_int(total_tickets)}
- Cubiertos registrados: {format_int(total_covers)}
- Ticket promedio: {format_money(avg_ticket)}
- Venta promedio por cubierto: {format_money(avg_cover)}
- Rubro lider por venta: {top_category['rubro']} ({top_category['share_venta']:.1%} del total de articulos)
- Producto lider por venta: {top_product['nombre']} ({top_product['share_venta']:.1%} del total de articulos)
- Registros con alertas de calidad: {format_int(len(summaries['alertas_calidad_datos']))}

## Lecturas de negocio

1. La base permite cruzar una mirada operativa, por tickets y cubiertos, con una mirada comercial, por producto y rubro.
2. Los rankings de productos y rubros ayudan a detectar que lineas explican mayor facturacion.
3. Las alertas de calidad marcan articulos sin rubro, productos inexistentes o valores atipicos que conviene corregir antes de tomar decisiones.

## Archivos generados

- `ventas_articulos_consolidada.csv`
- `ventas_tickets_consolidada.csv`
- `resumen_mensual_tickets.csv`
- `ranking_productos.csv`
- `ventas_por_rubro.csv`
- `alertas_calidad_datos.csv`
{chr(10).join(f"- `{file_name}`" for file_name in chart_files)}
"""
    (output_dir / "reporte_ejecutivo.md").write_text(report, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analisis de ventas de una vermuteria.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("."),
        help="Carpeta donde estan los Excel originales.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Carpeta donde se guardan CSV, graficos y reporte.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data_dir = args.data_dir.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()

    article_sales = read_article_sales(data_dir)
    ticket_sales = read_ticket_sales(data_dir)
    summaries = build_summaries(article_sales, ticket_sales)
    save_outputs(article_sales, ticket_sales, summaries, output_dir)

    total_sales = ticket_sales["total"].sum()
    total_tickets = ticket_sales["comprobante"].nunique()
    avg_ticket = total_sales / total_tickets

    print("Analisis terminado")
    print(f"Venta total: {format_money(total_sales)}")
    print(f"Tickets: {format_int(total_tickets)}")
    print(f"Ticket promedio: {format_money(avg_ticket)}")
    print(f"Resultados guardados en: {output_dir}")


if __name__ == "__main__":
    main()
