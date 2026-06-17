# Mini-proyecto: Análisis de ventas por artículos de una vermutería

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

pd.set_option('display.max_rows', 100)
pd.set_option('display.max_columns', 50)

carpeta = Path('.')

archivos = {
    '2026-01': carpeta / 'Ventas por artículos 17-06-2026.xlsx',
    '2026-02': carpeta / 'Ventas por artículos 17-06-2026 (1).xlsx',
    '2026-03': carpeta / 'Ventas por artículos 17-06-2026 (2).xlsx',
}

def leer_ventas_articulos(ruta, mes):
    df = pd.read_excel(ruta, sheet_name='data', header=2)
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(' ', '_')
    )
    df['mes'] = mes
    df['unidades'] = pd.to_numeric(df['unidades'], errors='coerce')
    df['venta'] = pd.to_numeric(df['venta'], errors='coerce')
    df['precio_promedio_unitario'] = df['venta'] / df['unidades']
    return df

bases = []

for mes, ruta in archivos.items():
    base_mes = leer_ventas_articulos(ruta, mes)
    bases.append(base_mes)

df = pd.concat(bases, ignore_index=True)

resumen_mensual = (
    df.groupby('mes')
    .agg(
        venta_total=('venta', 'sum'),
        unidades=('unidades', 'sum'),
        productos_distintos=('nombre', 'nunique')
    )
    .reset_index()
)

venta_total = df['venta'].sum()
unidades_total = df['unidades'].sum()
productos_distintos = df['nombre'].nunique()
precio_promedio = venta_total / unidades_total

print(f'Venta total: ${venta_total:,.0f}')
print(f'Unidades vendidas: {unidades_total:,.0f}')
print(f'Productos distintos: {productos_distintos}')
print(f'Precio promedio por unidad: ${precio_promedio:,.0f}')

ranking_productos = (
    df.groupby(['codigo', 'nombre', 'rubro'])
    .agg(
        venta_total=('venta', 'sum'),
        unidades=('unidades', 'sum')
    )
    .reset_index()
)

ranking_productos['precio_promedio'] = ranking_productos['venta_total'] / ranking_productos['unidades']
ranking_productos = ranking_productos.sort_values('venta_total', ascending=False)

ventas_por_rubro = (
    df.groupby('rubro')
    .agg(
        venta_total=('venta', 'sum'),
        unidades=('unidades', 'sum'),
        productos_distintos=('nombre', 'nunique')
    )
    .reset_index()
    .sort_values('venta_total', ascending=False)
)

ventas_por_rubro['share_venta'] = ventas_por_rubro['venta_total'] / ventas_por_rubro['venta_total'].sum()

alertas = df[
    (df['rubro'].eq('Sin Rubro')) |
    (df['nombre'].str.contains('Inex', case=False, na=False)) |
    (df['venta'] < 0) |
    (df['unidades'] <= 0) |
    ((df['venta'] == 0) & (df['unidades'] > 0))
].copy()

print('\nResumen mensual:')
print(resumen_mensual)

print('\nTop 10 productos:')
print(ranking_productos.head(10))

print('\nVentas por rubro:')
print(ventas_por_rubro)

print('\nAlertas de calidad:')
print(alertas)

df.to_csv('ventas_articulos_consolidada.csv', index=False, encoding='utf-8-sig')
ranking_productos.to_csv('ranking_productos.csv', index=False, encoding='utf-8-sig')
ventas_por_rubro.to_csv('ventas_por_rubro.csv', index=False, encoding='utf-8-sig')
alertas.to_csv('alertas_calidad_datos.csv', index=False, encoding='utf-8-sig')
