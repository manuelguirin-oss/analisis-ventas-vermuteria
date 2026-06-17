# Analisis de ventas de una vermuteria

Proyecto de analisis de datos aplicado a un comercio gastronomico. El objetivo fue transformar reportes Excel exportados desde el sistema de ventas en un analisis reproducible con Python, indicadores comerciales, visualizaciones y alertas de calidad de datos.

## Resumen del proyecto

Se analizaron ventas de enero a marzo de 2026 a partir de dos tipos de reportes:

- Ventas detalladas por ticket.
- Ventas agrupadas por articulo.

El trabajo consolida los archivos originales, normaliza columnas, calcula KPIs y genera salidas listas para revisar: CSV limpios, graficos y un reporte ejecutivo.

## Herramientas utilizadas

- Python
- pandas
- openpyxl
- matplotlib
- Git y GitHub

## Principales indicadores

| Indicador | Resultado |
|---|---:|
| Venta total analizada | $70.087.575 |
| Tickets analizados | 1.525 |
| Cubiertos registrados | 3.309 |
| Ticket promedio | $45.959 |
| Venta promedio por cubierto | $21.181 |
| Rubro lider | Comidas |
| Producto lider | BOTELLA MARTINI SODA |
| Registros con alertas de calidad | 26 |

## Hallazgos principales

- **Comidas fue el rubro de mayor facturacion**, con el 45,8% de la venta por articulos.
- **BOTELLA MARTINI SODA fue el producto lider**, representando el 11,1% de la venta total por articulos.
- **Marzo tuvo el ticket promedio mas alto** del periodo, aunque con menor cantidad de tickets que enero y febrero.
- **Jueves fue el dia con mayor facturacion acumulada**, con $16.359.740 en ventas.
- Se detectaron **26 registros con alertas de calidad**, principalmente articulos sin rubro o productos marcados como inexistentes.

## Visualizaciones

### Evolucion mensual de ventas

![Evolucion mensual de ventas](resultados/grafico_evolucion_mensual.png)

### Ventas por rubro

![Ventas por rubro](resultados/grafico_ventas_por_rubro.png)

### Top 10 productos

![Top 10 productos](resultados/grafico_top_productos.png)

## Archivos del proyecto

| Archivo | Descripcion |
|---|---|
| `analisis_ventas_vermuteria.py` | Script principal del proyecto. Lee los Excel, limpia datos, calcula indicadores y genera resultados. |
| `mini_proyecto_ventas_vermuteria.py` | Primera version del analisis, conservada como antecedente del desarrollo. |
| `requirements.txt` | Librerias necesarias para ejecutar el proyecto. |
| `resultados/reporte_ejecutivo.md` | Reporte resumido con indicadores y lecturas de negocio. |
| `resultados/ranking_productos.csv` | Ranking de productos por facturacion. |
| `resultados/ventas_por_rubro.csv` | Ventas agrupadas por rubro. |
| `resultados/resumen_mensual_tickets.csv` | KPIs mensuales de tickets, cubiertos y ticket promedio. |
| `resultados/alertas_calidad_datos.csv` | Registros que requieren revision por posibles problemas de datos. |

## Como ejecutar el proyecto

Instalar dependencias:

```bash
pip install -r requirements.txt
```

Ejecutar el analisis desde la carpeta del proyecto:

```bash
python analisis_ventas_vermuteria.py --data-dir "." --output-dir "resultados"
```

El script genera automaticamente los CSV consolidados, el reporte ejecutivo y los graficos.

## Privacidad de datos

Los archivos Excel originales no se incluyen en este repositorio para proteger la informacion operativa del comercio. El repositorio conserva el codigo, los resultados procesados y las visualizaciones necesarias para mostrar el flujo de trabajo analitico.

## Valor para negocio

Este proyecto muestra como pasar de exportaciones operativas a informacion accionable. Permite identificar rubros lideres, productos con mayor facturacion, evolucion de ventas, comportamiento por dia de la semana y problemas de calidad de datos que deberian corregirse antes de tomar decisiones comerciales.

## Descripcion breve para CV

**Analisis de ventas para comercio gastronomico:** desarrolle un pipeline en Python para consolidar reportes Excel, limpiar datos comerciales y construir KPIs de facturacion, ticket promedio, productos lideres, rubros y calidad de datos. Genere reportes CSV, visualizaciones y un resumen ejecutivo orientado a decisiones de negocio.
