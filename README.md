# Analisis de ventas de una vermuteria

Mini proyecto de analisis de datos aplicado a un comercio gastronomico. El objetivo es consolidar reportes Excel exportados desde el sistema de ventas, limpiar la informacion y generar indicadores accionables para entender ventas, tickets, rubros, productos y calidad de datos.

## Objetivo

Transformar archivos operativos de ventas en un reporte reproducible que responda:

- Cuanto se vendio por mes.
- Cual fue el ticket promedio y la venta por cubierto.
- Que rubros y productos explicaron mayor facturacion.
- Que registros necesitan revision por problemas de calidad de datos.

## Herramientas

- Python
- pandas
- matplotlib
- Excel como fuente de datos

## Estructura esperada de datos

El script espera una carpeta con archivos similares a:

- `Ventas Detalladas_ (...).xlsx`
- `Ventas por articulos (...).xlsx`

Los reportes deben tener una hoja llamada `data`, como los exportados por el sistema original.

## Como ejecutarlo

Desde esta carpeta:

```bash
python analisis_ventas_vermuteria.py --data-dir "C:\Users\manue\OneDrive\Desktop\Proyecto Vermuteria" --output-dir "resultados"
```

## Resultados generados

- `ventas_articulos_consolidada.csv`
- `ventas_tickets_consolidada.csv`
- `resumen_mensual_articulos.csv`
- `resumen_mensual_tickets.csv`
- `ranking_productos.csv`
- `ventas_por_rubro.csv`
- `alertas_calidad_datos.csv`
- `reporte_ejecutivo.md`
- Graficos PNG de evolucion mensual, rubros y top productos.

## Indicadores del proyecto

El analisis calcula:

- Venta total.
- Cantidad de tickets.
- Cubiertos registrados.
- Ticket promedio.
- Venta promedio por cubierto.
- Ranking de productos por venta.
- Ranking de rubros por venta.
- Alertas de calidad de datos.

## Valor para negocio

Este proyecto simula una tarea real de analisis comercial: pasar de exportaciones crudas del sistema a una lectura clara para tomar decisiones. Permite detectar productos lideres, categorias relevantes, evolucion mensual y datos que deben corregirse antes de usarse en reportes gerenciales.

## Posible descripcion para CV

**Analisis de ventas para comercio gastronomico:** desarrolle un pipeline en Python para consolidar reportes Excel, limpiar datos comerciales y construir KPIs de ventas, ticket promedio, rubros, productos y calidad de datos. Genere reportes CSV, visualizaciones y un resumen ejecutivo orientado a decisiones de negocio.
