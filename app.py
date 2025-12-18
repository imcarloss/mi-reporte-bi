import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# 1. Configuración de la página y Tema Claro
st.set_page_config(page_title="BI Dashboard Pro", layout="wide")

# Estilos para forzar el fondo claro y diseño de tarjetas
st.markdown("""
    <style>
    .stApp { background-color: #000000; }
    [data-testid="stMetricValue"] { color: #1E3A8A; font-size: 32px; }
    .stPlotlyChart { background-color: #ffffff; border-radius: 15px; }
    </style>
    """, unsafe_allow_html=True)

# 2. Carga Automatizada (Detecta cambios en el archivo)
@st.cache_data(ttl=60) # Se refresca automáticamente cada 60 segundos o si el archivo cambia
def get_data():
    df = pd.read_excel("datos_reporte.xlsx")
    df.columns = [str(c).strip() for c in df.columns]
    # Usamos posiciones de columnas para evitar errores de nombres
    df['Fecha_Norm'] = pd.to_datetime(df.iloc[:, 0], dayfirst=True)
    return df

try:
    df = get_data()
    
    # Nombres de columnas por posición para los gráficos
    c_vendedor = df.columns[2]
    c_zona = df.columns[3]
    c_ciudad = df.columns[4]
    c_lat = df.columns[5]
    c_lon = df.columns[6]
    c_cat = df.columns[7]
    c_venta = df.columns[8]
    c_costo = df.columns[9]
    c_unidades = df.columns[10]

    # 3. Sidebar con Filtros Avanzados
    st.sidebar.header("🎯 Panel de Filtros")
    
    # Filtro de Fecha (Rango)
    fecha_min = df['Fecha_Norm'].min().date()
    fecha_max = df['Fecha_Norm'].max().date()
    rango_fecha = st.sidebar.date_input("Selecciona Rango de Fechas", [fecha_min, fecha_max])

    # Otros filtros
    vendedores = st.sidebar.multiselect("Vendedores", df[c_vendedor].unique(), default=df[c_vendedor].unique())
    zonas = st.sidebar.multiselect("Zonas", df[c_zona].unique(), default=df[c_zona].unique())

    # Aplicar Filtros
    if len(rango_fecha) == 2:
        df_f = df[(df['Fecha_Norm'].dt.date >= rango_fecha[0]) & (df['Fecha_Norm'].dt.date <= rango_fecha[1])]
    else:
        df_f = df
    df_f = df_f[df_f[c_vendedor].isin(vendedores) & df_f[c_zona].isin(zonas)]

    # 4. KPIs Principales
    st.title("💼 Dashboard de Operaciones")
    st.markdown(f"**Datos actualizados:** {datetime.now().strftime('%H:%M:%S')}")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Ingresos", f"${df_f[c_venta].sum():,.0f}")
    m2.metric("Unidades", f"{df_f[c_unidades].sum():,}")
    m3.metric("Ticket Promedio", f"${df_f[c_venta].mean():,.2f}")
    m4.metric("Ciudades", f"{df_f[c_ciudad].nunique()}")

    st.divider()

    # 5. Bloque de Gráficas Adicionales (Total 7 gráficas con las anteriores)
    
    # FILA 1: Tiempo y Mapa
    col1, col2 = st.columns([1.2, 0.8])
    with col1:
        st.subheader("🗓️ Ventas en el Tiempo")
        fig1 = px.area(df_f, x='Fecha_Norm', y=c_venta, color_discrete_sequence=['#3B82F6'])
        st.plotly_chart(fig1, use_container_width=True)
    with col2:
        st.subheader("📍 Mapa Geográfico")
        fig2 = px.scatter_mapbox(df_f, lat=c_lat, lon=c_lon, size=c_unidades, color=c_zona, zoom=3, mapbox_style="carto-positron")
        st.plotly_chart(fig2, use_container_width=True)

    # FILA 2: Pastel, Anillo y Barras Horizontales
    col3, col4, col5 = st.columns(3)
    with col3:
        st.subheader("🍕 Distribución por Categoría (Pastel)")
        fig3 = px.pie(df_f, names=c_cat, values=c_venta, hole=0, color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig3, use_container_width=True)
    with col4:
        st.subheader("🍩 Ventas por Zona (Anillo)")
        fig4 = px.pie(df_f, names=c_zona, values=c_venta, hole=0.5, color_discrete_sequence=px.colors.qualitative.Prism)
        st.plotly_chart(fig4, use_container_width=True)
    with col5:
        st.subheader("🥇 Top Vendedores (Barras H)")
        fig5 = px.bar(df_f, x=c_venta, y=c_vendedor, orientation='h', color=c_vendedor)
        st.plotly_chart(fig5, use_container_width=True)

    # FILA 3: Dispersión y Treemap (Analítica avanzada)
    col6, col7 = st.columns(2)
    with col6:
        st.subheader("⚖️ Ventas vs Costos (Dispersión)")
        fig6 = px.scatter(df_f, x=c_costo, y=c_venta, size=c_unidades, color=c_cat, hover_data=[c_ciudad])
        st.plotly_chart(fig6, use_container_width=True)
    with col7:
        st.subheader("🌳 Composición de Ventas (Treemap)")
        fig7 = px.treemap(df_f, path=[c_zona, c_cat], values=c_venta, color=c_venta)
        st.plotly_chart(fig7, use_container_width=True)

except Exception as e:
    st.error(f"Error: {e}")