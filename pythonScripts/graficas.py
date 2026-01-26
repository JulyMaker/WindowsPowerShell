import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import yfinance as yf
import matplotlib.gridspec as gridspec
import matplotlib.ticker as ticker

#plt.style.use('dark_background')
plt.style.use('seaborn-v0_8')

def today():
    return datetime.now().strftime("%Y-%m-%d")

# Fechas y valores referencia
today = today()
print(f"📅 Fecha de hoy: {today}")

periodos = [
    {
        'nombre': 'Period 1',
        'fecha_inicio': "2022-01-24",
        'fecha_fin': today,
        'precio_referencia': 54.28
    },
    {
        'nombre': 'Period 2', 
        'fecha_inicio': "2023-06-17",
        'fecha_fin': today,
        'precio_referencia': 36.65  # Puedes ajustar este valor
    },
    {
        'nombre': 'Period 3',
        'fecha_inicio': "2025-06-17",
        'fecha_fin': today,
        'precio_referencia': 33.17
    }
]

# Dassault Systèmes (ticker: DSY.PA)
def getData(ticker, fecha_inicio, fecha_fin):
    """
    Datos históricos de acciones desde Yahoo Finance
    """
    try:
        datos = yf.download(ticker, start=fecha_inicio, end=fecha_fin, auto_adjust=True, progress=False)
        return datos
    except Exception as e:
        print(f"Error al descargar datos: {e}")
        return None

def yAxis(ax, datos, precio_ref, num_ticks=10):
    """Configura el eje Y con ticks más densos"""
    y_min = min(np.min(datos), precio_ref) * 0.98
    y_max = max(np.max(datos), precio_ref) * 1.02
    
    # Configurar ticks automáticos
    ax.yaxis.set_major_locator(ticker.MaxNLocator(num_ticks))
    ax.set_ylim(y_min, y_max)
    ax.tick_params(axis='y', labelsize=8)
    
    # Añadir grid para mejor lectura
    ax.grid(True, alpha=0.3, axis='y')

allData = []
numTicks = 15

for i, periodo in enumerate(periodos):
    print(f"\n🔍 Obteniendo datos para {periodo['nombre']}...")
    print(f"   Desde: {periodo['fecha_inicio']} hasta: {periodo['fecha_fin']}")
    
    df = getData("DSY.PA", periodo['fecha_inicio'], periodo['fecha_fin'])
    
    if df is not None and not df.empty:
        precios = df[('Close', 'DSY.PA')].values
        fechas = df.index
        
        periodoData = {
            'nombre': periodo['nombre'],
            'fecha_inicio': periodo['fecha_inicio'],
            'fecha_fin': periodo['fecha_fin'],
            'precio_referencia': periodo['precio_referencia'],
            'precios': precios,
            'fechas': fechas,
            'df': df
        }
        
        allData.append(periodoData)
        
        print(f"   ✅ Datos obtenidos: {len(precios)} días")
        print(f"   📊 Precio mínimo: {np.min(precios):.2f}€")
        print(f"   📈 Precio máximo: {np.max(precios):.2f}€")
        print(f"   📊 Precio promedio: {np.mean(precios):.2f}€")
    else:
        print(f"   ❌ No se pudieron obtener datos para {periodo['nombre']}")

if not allData:
    print("No se obtuvieron datos para ningún período. Verifica las fechas.")
    exit()

fig, axs = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle(f'Evolution of Actions - Dassault Systèmes (DSY.PA)\n'
            f'Analysis by Key Periods – Updated: {today}', 
            fontsize=12, fontweight='bold')

# Graficas barras 3
for i, periodoData in enumerate(allData):
    if i >= 3:
        break
        
    precios = periodoData['precios']
    fechas = periodoData['fechas']
    precio_ref = periodoData['precio_referencia']
    nombre = periodoData['nombre']
    
    # Para gráficas de barras, usar solo los últimos 20 días para mejor visualización
    num_barras = len(precios) #min(20, len(precios))
    datos_barras = precios[-num_barras:]
    fechas_barras = fechas[-num_barras:]
    
    # Preparar datos para barras que parten desde la referencia
    barras_alturas = []
    barras_base = []
    colores = []
    
    for precio in datos_barras:
        if precio >= precio_ref:
            altura = precio - precio_ref
            base = precio_ref
            color = 'green'
        else:
            altura = precio_ref - precio
            base = precio
            color = 'red'
        
        barras_alturas.append(altura)
        barras_base.append(base)
        colores.append(color)
    
    # Crear gráfica de barras
    barras = axs[0, i].bar(range(len(datos_barras)), barras_alturas, 
                         bottom=barras_base, color=colores, alpha=0.7,
                         edgecolor='black', linewidth=0.5)

    # Línea de referencia
    axs[0, i].axhline(y=precio_ref, color='blue', linestyle='--', 
                    linewidth=2, label=f'Ref: {precio_ref:.2f}€')
    
    # Añadir valores en las barras
    if len(precios) < 30:
      for idx, (barra, precio) in enumerate(zip(barras, datos_barras)):
        altura = barra.get_height()
        y_pos = barra.get_y() + altura / 2
        axs[0, i].text(barra.get_x() + barra.get_width()/2, y_pos,
                     f'{precio:.1f}', ha='center', va='center', 
                     fontsize=7, fontweight='bold',
                     color='white' if altura > 1 else 'black')
    
    # Formatear título y ejes
    fecha_inicio_str = periodoData['fecha_inicio']
    fecha_fin_str = periodoData['fecha_fin']
    axs[0, i].set_title(f'{nombre}\n{fecha_inicio_str} to {fecha_fin_str}\n'
                       f'Total {num_barras} days', fontsize=11, fontweight='bold')
    
    axs[0, i].set_xticks(range(len(datos_barras)))
    #axs[0, i].set_xticklabels([fecha.strftime("%d/%m") for fecha in fechas_barras], 
    #                        rotation=45, fontsize=8)
    num_fechas = len(fechas_barras)
    if num_fechas <= 20:
      # Mostrar todas las fechas
      axs[0, i].set_xticks(range(num_fechas))
      axs[0, i].set_xticklabels([fecha.strftime("%d/%m/%y") for fecha in fechas_barras], 
                              rotation=45, fontsize=8)
    else:
      # Mostrar máximo 30 fechas espaciadas uniformemente
      intervalo = max(1, num_fechas // 20)
      indices = range(0, num_fechas, intervalo)
      axs[0, i].set_xticks(indices)
      axs[0, i].set_xticklabels([fechas_barras[i].strftime("%d/%m/%y") for i in indices], 
                              rotation=45, fontsize=8)

    axs[0, i].legend(fontsize=9)
    axs[0, i].grid(True, alpha=0.3, axis='y')
    axs[0, i].set_ylabel('Price (€)', fontsize=10)

    # Ajustar límites del eje Y para mejor visualización
    #y_min = min(np.min(datos_barras), precio_ref) * 0.98
    #y_max = max(np.max(datos_barras), precio_ref) * 1.02
    #axs[0, i].set_ylim(y_min, y_max)
    axs[0, i].set_xlim(-0.5, len(datos_barras) - 0.5)
    yAxis(axs[0,i], datos_barras, precio_ref, numTicks)

# GRÁFICAS LINEALES (3 períodos)
for i, periodoData in enumerate(allData):
    if i >= 3:  # Máximo 3 gráficas
        break
        
    precios = periodoData['precios']
    fechas = periodoData['fechas']
    precio_ref = periodoData['precio_referencia']
    nombre = periodoData['nombre']
    
    # Crear gráfica lineal con colores segmentados
    x = range(len(precios))
    y = precios
    
    # Encontrar puntos donde la línea cruza el precio de referencia
    por_encima = y > precio_ref
    if len(y) > 1:
        cambios = np.where(np.diff(por_encima))[0]
        
        # Dividir en segmentos
        segmentos_indices = [0] + list(cambios + 1) + [len(y)]
        
        for j in range(len(segmentos_indices) - 1):
            start_idx = segmentos_indices[j]
            end_idx = segmentos_indices[j+1]
            
            if start_idx < len(y):
                segmento_x = x[start_idx:end_idx]
                segmento_y = y[start_idx:end_idx]
                color = 'green' if y[start_idx] > precio_ref else 'red'
                axs[1, i].plot(segmento_x, segmento_y, color=color, linewidth=2)
    else:
        color = 'green' if y[0] > precio_ref else 'red'
        axs[1, i].plot(x, y, color=color, linewidth=2)
    
    axs[1, i].axhline(y=precio_ref, color='blue', linestyle='--', 
                    linewidth=2, label=f'Ref: {precio_ref:.2f}€')
    
    # Formatear título y ejes
    fecha_inicio_str = periodoData['fecha_inicio']
    fecha_fin_str = periodoData['fecha_fin']
    #axs[1, i].set_title(f'{nombre}\n{fecha_inicio_str} a {fecha_fin_str}\n'
    #                   f'Total: {len(precios)} días', fontsize=11, fontweight='bold')
    
    # Mostrar menos etiquetas en el eje x para mejor legibilidad
    xtick_interval = max(1, len(precios) // 6)
    axs[1, i].set_xticks(range(0, len(precios), xtick_interval))
    axs[1, i].set_xticklabels([fechas[i].strftime("%d/%m/%y") 
                             for i in range(0, len(precios), xtick_interval)], 
                            rotation=45, fontsize=8)
    axs[1, i].legend(fontsize=9)
    axs[1, i].grid(True, alpha=0.3)
    axs[1, i].set_ylabel('Price (€)', fontsize=10)
    axs[1, i].set_xlabel('Date', fontsize=9)
    yAxis(axs[1,i], precios, precio_ref, numTicks)

plt.tight_layout()
plt.show()

# GRÁFICA COMPARATIVA DE TODOS LOS PERÍODOS
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10))

# Subgráfica 1: Evolución temporal completa (superpuesta)
colores_periodos = ['red', 'blue', 'green']
nombres_leyenda = []

for i, periodoData in enumerate(allData):
    precios = periodoData['precios']
    fechas = periodoData['fechas']
    precio_ref = periodoData['precio_referencia']
    nombre = periodoData['nombre']
    
    # Graficar cada período
    x = range(len(precios))
    ax1.plot(fechas, precios, color=colores_periodos[i], linewidth=2, 
             label=f"{nombre} (Ref: {precio_ref}€)")
    
    # Línea de referencia para cada período
    ax1.axhline(y=precio_ref, color=colores_periodos[i], linestyle='--', 
               alpha=0.5, linewidth=1)

ax1.set_title(f'Comparative Evolution - All Periods\nDSY.PA - Updated: {today}', 
             fontsize=12, fontweight='bold')
#ax1.set_xlabel('Fecha')
ax1.set_ylabel('Price (€)')
ax1.legend()
ax1.grid(True, alpha=0.3)
ax1.tick_params(axis='x', rotation=45)

# Subgráfica 2: Estadísticas comparativas
metricas = []
nombres = []
precios_refs = []
dias_encima = []
dias_debajo = []

for periodoData in allData:
    precios = periodoData['precios']
    precio_ref = periodoData['precio_referencia']
    
    metricas.extend([
        np.min(precios),
        np.mean(precios), 
        np.max(precios)
    ])
    nombres.extend([
        f"{periodoData['nombre']}\nMín",
        f"{periodoData['nombre']}\nProm", 
        f"{periodoData['nombre']}\nMáx"
    ])
    precios_refs.extend([precio_ref, precio_ref, precio_ref])
    
    dias_encima.append(np.sum(precios >= precio_ref))
    dias_debajo.append(np.sum(precios < precio_ref))

# Gráfica de barras comparativa
x_pos = range(len(metricas))
barras_metricas = ax2.bar(x_pos, metricas, alpha=0.7, 
                         color=['lightcoral', 'lightblue', 'lightgreen'] * len(allData))

# Añadir líneas de referencia
for i, ref in enumerate(precios_refs):
    ax2.axhline(y=ref, color='red' if i % 3 == 0 else 'blue' if i % 3 == 1 else 'green', 
               linestyle=':', alpha=0.7, linewidth=1)

# Añadir valores en las barras
for barra, valor in zip(barras_metricas, metricas):
    ax2.text(barra.get_x() + barra.get_width()/2, barra.get_height() + 0.1,
            f'{valor:.2f}', ha='center', va='bottom', fontsize=8)

ax2.set_xticks(x_pos)
ax2.set_xticklabels(nombres, rotation=0)
ax2.set_title('Comparative Metrics by Period', fontsize=14, fontweight='bold')
ax2.set_ylabel('Price (€)')
ax2.grid(True, alpha=0.3, axis='y')

# Añadir texto informativo
info_text = "Summary by Period:\n"
for i, periodoData in enumerate(allData):
    precios = periodoData['precios']
    precio_ref = periodoData['precio_referencia']
    total_dias = len(precios)
    porc_encima = (np.sum(precios >= precio_ref) / total_dias) * 100
    
    info_text += f"\n{periodoData['nombre']}: {total_dias} days, {porc_encima:.1f}% ≥ reference"

ax2.text(0.02, 0.98, info_text, transform=ax2.transAxes, verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8), fontsize=9)

plt.tight_layout()
plt.show()


# Crear figura con 1 arriba grande y 3 abajo pequeñas
fig = plt.figure(figsize=(16, 9))
gs = gridspec.GridSpec(2, 1, height_ratios=[2, 1], hspace=0.2)

# Gráfica grande arriba - Evolución temporal completa
ax1 = fig.add_subplot(gs[0])

# Contenedor para las 3 gráficas lineales de abajo
gs_abajo = gridspec.GridSpecFromSubplotSpec(1, 3, subplot_spec=gs[1], wspace=0.2)
ax2 = fig.add_subplot(gs_abajo[0])
ax3 = fig.add_subplot(gs_abajo[1])
ax4 = fig.add_subplot(gs_abajo[2])

# Lista de axes para las gráficas de abajo
axes_abajo = [ax2, ax3, ax4]

# Subgráfica 1: Evolución temporal completa (superpuesta)
colores_periodos = ['red', 'blue', 'green']
nombres_leyenda = []

for i, periodoData in enumerate(allData):
    precios = periodoData['precios']
    fechas = periodoData['fechas']
    precio_ref = periodoData['precio_referencia']
    nombre = periodoData['nombre']
    
    # Graficar cada período
    x = range(len(precios))
    ax1.plot(fechas, precios, color=colores_periodos[i], linewidth=2, 
             label=f"{nombre} (Ref: {precio_ref}€)")
    
    # Línea de referencia para cada período
    ax1.axhline(y=precio_ref, color=colores_periodos[i], linestyle='--', 
               alpha=0.5, linewidth=1)

ax1.set_title(f'Comparative Evolution - All Periods\nDSY.PA - Updated: {today}', 
             fontsize=12, fontweight='bold')
#ax1.set_xlabel('Fecha')
ax1.set_ylabel('Price (€)')
ax1.legend()
ax1.grid(True, alpha=0.3)
ax1.tick_params(axis='x', rotation=45)

# GRÁFICAS LINEALES (3 períodos)
for i, periodoData in enumerate(allData):
    if i >= 3:  # Máximo 3 gráficas
        break
        
    precios = periodoData['precios']
    fechas = periodoData['fechas']
    precio_ref = periodoData['precio_referencia']
    nombre = periodoData['nombre']
    
    ax_actual = axes_abajo[i]

    # Crear gráfica lineal con colores segmentados
    x = range(len(precios))
    y = precios
    
    # Encontrar puntos donde la línea cruza el precio de referencia
    por_encima = y > precio_ref
    if len(y) > 1:
        cambios = np.where(np.diff(por_encima))[0]
        
        # Dividir en segmentos
        segmentos_indices = [0] + list(cambios + 1) + [len(y)]
        
        for j in range(len(segmentos_indices) - 1):
            start_idx = segmentos_indices[j]
            end_idx = segmentos_indices[j+1]
            
            if start_idx < len(y):
                segmento_x = x[start_idx:end_idx]
                segmento_y = y[start_idx:end_idx]
                color = 'green' if y[start_idx] > precio_ref else 'red'
                ax_actual.plot(segmento_x, segmento_y, color=color, linewidth=1.5)
    else:
        color = 'green' if y[0] > precio_ref else 'red'
        ax_actual.plot(x, y, color=color, linewidth=1.5)
    
    ax_actual.axhline(y=precio_ref, color='blue', linestyle='--', 
                    linewidth=1.5, label=f'Ref: {precio_ref:.2f}€')
    
    # Formatear título y ejes
    fecha_inicio_str = periodoData['fecha_inicio']
    fecha_fin_str = periodoData['fecha_fin']
    #axs[1, i].set_title(f'{nombre}\n{fecha_inicio_str} a {fecha_fin_str}\n'
    #                   f'Total: {len(precios)} días', fontsize=11, fontweight='bold')
    
    # Mostrar menos etiquetas en el eje x para mejor legibilidad
    xtick_interval = max(1, len(precios) // 6)
    ax_actual.set_xticks(range(0, len(precios), xtick_interval))
    ax_actual.set_xticklabels([fechas[i].strftime("%d/%m/%y") 
                       for i in range(0, len(precios), xtick_interval)], 
                      rotation=45, fontsize=8)
    ax_actual.legend(fontsize=9)
    ax_actual.grid(True, alpha=0.3)
    ax_actual.set_ylabel('Price (€)', fontsize=10)
    ax_actual.set_xlabel('Date', fontsize=9)

plt.tight_layout(pad=1.0)  # Reducir padding general
plt.subplots_adjust(top=0.95, bottom=0.08)  # Ajustar top y bottom
plt.show()

# Show final summary
print(f"\n" + "="*70)
print("📊 FINAL SUMMARY - DASSAULT SYSTÈMES")
print("="*70)

for periodoData in allData:
    precios = periodoData['precios']
    precio_ref = periodoData['precio_referencia']
    total_dias = len(precios)
    dias_encima = np.sum(precios >= precio_ref)
    dias_debajo = np.sum(precios < precio_ref)
    porc_encima = (dias_encima / total_dias) * 100
    
    print(f"\n{periodoData['nombre']}:")
    print(f"   Period: {periodoData['fecha_inicio']} a {periodoData['fecha_fin']}")
    print(f"   Reference price: {precio_ref:.2f}€")
    print(f"   Current price: {precios[-1]:.2f}€")
    print(f"   Total days: {total_dias}")
    print(f"   Days ≥ reference: {dias_encima} ({porc_encima:.1f}%)")
    print(f"   Days < reference: {dias_debajo} ({100-porc_encima:.1f}%)")
    #print(f"   Rentabilidad vs referencia: {((precios[-1] - precio_ref) / precio_ref * 100):+.1f}%")

print(f"\n✅ Análisis completado")