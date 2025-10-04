import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import folium_static
import geopandas as gpd
from folium.plugins import MarkerCluster
import numpy as np
from streamlit_option_menu import option_menu
import os
import requests
import json

st.set_page_config(
    page_title="Dashboard Turismo Colombia",
    page_icon="🏔️",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data():
    try:
        df = pd.read_csv("app/data/turismo_nacional.csv")
        return df
    except Exception as e:
        st.error(f"Error cargando datos: {e}")
        return None

@st.cache_data
def load_colombia_geojson():
    """Cargar GeoJSON de Colombia desde URL"""
    try:
        url = "https://raw.githubusercontent.com/john-guerra/colombia_maps/master/colombia.geo.json"
        response = requests.get(url)
        return response.json()
    except:
        return None

df = load_data()
colombia_geojson = load_colombia_geojson()

if df is None:
    st.error("No se pudieron cargar los datos. Verifica la ruta del archivo CSV.")
    st.stop()

depto_mapping = {
    'Bogotá D.C.': 'Bogotá D.C.',
    'Valle del Cauca': 'Valle del Cauca', 
    'Antioquia': 'Antioquia',
    'Santander': 'Santander',
    'Nariño': 'Nariño',
    'Cundinamarca': 'Cundinamarca',
    'Córdoba': 'Córdoba',
    'Atlántico': 'Atlántico',
    'Magdalena': 'Magdalena',
    'Bolívar': 'Bolívar'
}

df['Departamento_geo'] = df['Departamento'].map(depto_mapping)

with st.sidebar:
    selected = option_menu(
        "Menú Principal",
        ["🏠 Contexto", "📊 Análisis", "🗺️ Georreferenciación"],
        icons=['house', 'bar-chart', 'map'],
        menu_icon="cast",
        default_index=0
    )

if selected == "🏠 Contexto":
    st.title("🏔️ Dashboard de Turismo en Colombia")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.image("https://images.unsplash.com/photo-1580234811497-9df7fd2f357e?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80", 
                caption="Turismo en Colombia - Diversidad de destinos")
    
    with col2:
        st.header("Contexto del Proyecto")
        st.markdown("""
        Este dashboard analiza el comportamiento turístico en Colombia a través de datos reales de 200 destinos.
        
        **Características principales:**
        - 11 departamentos analizados
        - 4 tipos de destino: Montaña, Playa, Ciudad, Selva  
        - 3 temporadas turísticas: Alta, Media, Baja
        - Datos georreferenciados para análisis espacial
        
        **Objetivos del análisis:**
        - Identificar patrones de visitantes por región
        - Analizar preferencias según tipo de destino
        - Optimizar estrategias de promoción turística
        - Visualizar distribución geográfica del turismo
        """)
    
    st.markdown("---")
    
    st.subheader("📈 Métricas Generales")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_visitantes = df['Visitantes'].sum()
        st.metric("Total Visitantes", f"{total_visitantes:,}")
    
    with col2:
        avg_visitantes = df['Visitantes'].mean()
        st.metric("Promedio por Destino", f"{avg_visitantes:,.0f}")
    
    with col3:
        deptos_unicos = df['Departamento'].nunique()
        st.metric("Departamentos", deptos_unicos)
    
    with col4:
        destinos_unicos = df['Destino'].nunique()
        st.metric("Tipos de Destino", destinos_unicos)
    
    st.subheader("🔍 Vista Previa de los Datos")
    st.dataframe(df.head(10), use_container_width=True)
    
    st.info("""
    **Interpretación inicial:** El dataset muestra una diversidad significativa en patrones turísticos, 
    con variaciones importantes entre departamentos y tipos de destino que merecen análisis detallado.
    """)

elif selected == "📊 Análisis":
    st.title("📊 Análisis Descriptivo del Turismo Colombiano")
    
    st.sidebar.header("🔧 Filtros de Análisis")
    
    temporadas_seleccionadas = st.sidebar.multiselect(
        "Temporadas",
        options=df['Temporada'].unique(),
        default=df['Temporada'].unique()
    )
    
    destinos_seleccionados = st.sidebar.multiselect(
        "Tipos de Destino",
        options=df['Destino'].unique(),
        default=df['Destino'].unique()
    )
    
    df_filtrado = df[
        (df['Temporada'].isin(temporadas_seleccionadas)) & 
        (df['Destino'].isin(destinos_seleccionados))
    ]
    
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Overview", "🏞️ Por Destino", "📅 Por Temporada", "📋 Detalles"])
    
    with tab1:
        st.subheader("Visión General del Comportamiento Turístico")
        
        col1, col2 = st.columns(2)
        
        with col1:
            visitas_por_depto = df_filtrado.groupby('Departamento')['Visitantes'].sum().sort_values(ascending=False)
            
            fig = px.bar(
                visitas_por_depto,
                title="Total de Visitantes por Departamento",
                labels={'value': 'Visitantes', 'index': 'Departamento'},
                color=visitas_por_depto.values,
                color_continuous_scale='viridis'
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            
            st.write("""
            **Análisis:** Se observa una distribución desigual de visitantes entre departamentos, 
            con algunos mostrando mayor capacidad de atracción turística que otros.
            """)
        
        with col2:
            destinos_count = df_filtrado['Destino'].value_counts()
            
            fig_pie = px.pie(
                values=destinos_count.values,
                names=destinos_count.index,
                title="Distribución por Tipo de Destino",
                hole=0.4
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
            st.write("""
            **Análisis:** Los diferentes tipos de destino muestran preferencias variadas, 
            reflejando la diversidad de oferta turística del país.
            """)
    
    with tab2:
        st.subheader("Análisis por Tipo de Destino")
        
        fig_comparativa = px.box(
            df_filtrado,
            x='Destino',
            y='Visitantes',
            color='Destino',
            title="Distribución de Visitantes por Tipo de Destino"
        )
        st.plotly_chart(fig_comparativa, use_container_width=True)
        
        pivot_table = df_filtrado.pivot_table(
            values='Visitantes',
            index='Destino',
            columns='Temporada',
            aggfunc='mean'
        ).fillna(0)
        
        fig_heatmap = px.imshow(
            pivot_table,
            title="Visitantes Promedio: Destino vs Temporada",
            aspect="auto",
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        st.info("""
        **Hallazgo:** Existen variaciones significativas en la afluencia según el tipo de destino y temporada, 
        lo que sugiere patrones estacionales específicos para cada categoría.
        """)
    
    with tab3:
        st.subheader("Análisis Temporal y Estacional")
        
        col1, col2 = st.columns(2)
        
        with col1:
            temp_stats = df_filtrado.groupby('Temporada')['Visitantes'].agg(['mean', 'sum', 'count'])
            temp_stats.columns = ['Promedio', 'Total', 'Cantidad Destinos']
            
            fig_bar = px.bar(
                temp_stats,
                y='Total',
                title="Total de Visitantes por Temporada",
                color=temp_stats.index,
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        
        with col2:
            fig_line = px.line(
                df_filtrado.groupby(['Temporada', 'Destino'])['Visitantes'].mean().reset_index(),
                x='Temporada',
                y='Visitantes',
                color='Destino',
                title="Visitantes Promedio por Temporada y Destino",
                markers=True
            )
            st.plotly_chart(fig_line, use_container_width=True)
        
        st.write("""
        **Interpretación:** La temporada alta muestra consistentemente mayores volúmenes de visitantes, 
        pero algunos destinos mantienen flujos estables durante todo el año.
        """)
    
    with tab4:
        st.subheader("Análisis Detallado y Estadísticas")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Estadísticas Descriptivas por Departamento**")
            stats_depto = df_filtrado.groupby('Departamento')['Visitantes'].agg([
                'count', 'mean', 'std', 'min', 'max', 'sum'
            ]).round(2)
            stats_depto.columns = ['Registros', 'Promedio', 'Desv.Std', 'Mínimo', 'Máximo', 'Total']
            st.dataframe(stats_depto, use_container_width=True)
        
        with col2:
            st.write("**Top 10 Destinos Más Visitados**")
            top_destinos = df_filtrado.nlargest(10, 'Visitantes')[['Departamento', 'Destino', 'Temporada', 'Visitantes']]
            st.dataframe(top_destinos, use_container_width=True)
        
        st.write("**Matriz de Correlación**")
        numeric_df = df_filtrado[['Latitud', 'Longitud', 'Visitantes']]
        corr_matrix = numeric_df.corr()
        
        fig_corr = px.imshow(
            corr_matrix,
            text_auto=True,
            aspect="auto",
            title="Correlación entre Variables Numéricas",
            color_continuous_scale='RdBu_r'
        )
        st.plotly_chart(fig_corr, use_container_width=True)

elif selected == "🗺️ Georreferenciación":
    st.title("🗺️ Georreferenciación del Turismo Colombiano")
    
    st.sidebar.header("🎚️ Controles del Mapa")
    
    variable_interes = st.sidebar.selectbox(
        "Variable a Visualizar",
        options=['Visitantes', 'Promedio Visitantes', 'Cantidad Destinos'],
        index=0
    )
    
    tipo_mapa = st.sidebar.selectbox(
        "Tipo de Visualización",
        options=['Mapa de Calor', 'Marcadores Agrupados', 'Mapa Coroplético'],
        index=0
    )
    
    datos_geo = df.groupby('Departamento').agg({
        'Visitantes': ['sum', 'mean', 'count'],
        'Latitud': 'first',
        'Longitud': 'first'
    }).round(2)
    
    datos_geo.columns = ['Total_Visitantes', 'Promedio_Visitantes', 'Cantidad_Destinos', 'Latitud', 'Longitud']
    datos_geo = datos_geo.reset_index()
    
    colombia_center = [4.5709, -74.2973]
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("Mapa Interactivo de Turismo en Colombia")
        
        if tipo_mapa == 'Mapa de Calor':
            m = folium.Map(location=colombia_center, zoom_start=5, tiles='CartoDB positron')
            
            heat_data = [[row['Latitud'], row['Longitud'], row['Visitantes']] for index, row in df.iterrows()]
            
            from folium.plugins import HeatMap
            HeatMap(heat_data, radius=15, blur=10, gradient={0.4: 'blue', 0.65: 'lime', 1: 'red'}).add_to(m)
            
        elif tipo_mapa == 'Marcadores Agrupados':
            m = folium.Map(location=colombia_center, zoom_start=5, tiles='CartoDB positron')
            marker_cluster = MarkerCluster().add_to(m)
            
            for idx, row in df.iterrows():
                folium.Marker(
                    location=[row['Latitud'], row['Longitud']],
                    popup=f"""
                    <b>Departamento:</b> {row['Departamento']}<br>
                    <b>Destino:</b> {row['Destino']}<br>
                    <b>Visitantes:</b> {row['Visitantes']:,}<br>
                    <b>Temporada:</b> {row['Temporada']}
                    """,
                    tooltip=f"{row['Departamento']} - {row['Destino']}",
                    icon=folium.Icon(
                        color='green' if row['Temporada'] == 'Alta' else 'blue' if row['Temporada'] == 'Media' else 'gray',
                        icon='info-sign'
                    )
                ).add_to(marker_cluster)
                
        else:  # Mapa Coroplético
            if colombia_geojson is not None:
                m = folium.Map(location=colombia_center, zoom_start=5, tiles='CartoDB positron')
                
                folium.Choropleth(
                    geo_data=colombia_geojson,
                    data=datos_geo,
                    columns=['Departamento', 'Total_Visitantes'],
                    key_on='properties.NOMBRE_DPT',
                    fill_color='YlOrRd',
                    fill_opacity=0.7,
                    line_opacity=0.2,
                    legend_name='Total de Visitantes por Departamento',
                    highlight=True
                ).add_to(m)
            else:
                m = folium.Map(location=colombia_center, zoom_start=5, tiles='CartoDB positron')
                st.warning("GeoJSON no disponible. Mostrando mapa base.")
        
        folium_static(m, width=800, height=600)
    
    with col2:
        st.subheader("📋 Información por Departamento")
        
        depto_seleccionado = st.selectbox(
            "Seleccionar Departamento",
            options=sorted(datos_geo['Departamento'].unique())
        )
        
        if depto_seleccionado:
            info_depto = datos_geo[datos_geo['Departamento'] == depto_seleccionado].iloc[0]
            destinos_depto = df[df['Departamento'] == depto_seleccionado]
            
            st.metric("Total Visitantes", f"{info_depto['Total_Visitantes']:,.0f}")
            st.metric("Promedio por Destino", f"{info_depto['Promedio_Visitantes']:,.0f}")
            st.metric("Número de Destinos", int(info_depto['Cantidad_Destinos']))
            
            st.write("**Destinos en este departamento:**")
            for _, destino in destinos_depto.iterrows():
                st.write(f"- {destino['Destino']}: {destino['Visitantes']:,} visitantes ({destino['Temporada']})")
    
    st.markdown("---")
    
    st.subheader("🔍 Análisis Espacial Avanzado")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_scatter = px.scatter_mapbox(
            datos_geo,
            lat="Latitud",
            lon="Longitud",
            size="Total_Visitantes",
            color="Total_Visitantes",
            hover_name="Departamento",
            hover_data=["Promedio_Visitantes", "Cantidad_Destinos"],
            color_continuous_scale=px.colors.cyclical.IceFire,
            zoom=4,
            height=500,
            title="Distribución Espacial de Visitantes por Departamento"
        )
        fig_scatter.update_layout(mapbox_style="open-street-map")
        fig_scatter.update_layout(margin={"r":0,"t":30,"l":0,"b":0})
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    with col2:
        st.write("**Insights Geográficos**")
        st.write("""
        **Patrones identificados:**
        - **Regiones Costeras**: Mayor concentración de destinos de playa
        - **Regiones Andinas**: Predominio de destinos de montaña y ciudad
        - **Centros Urbanos**: Alta concentración de visitantes en ciudades principales
        
        **Recomendaciones estratégicas:**
        - Desarrollar corredores turísticos regionales
        - Potenciar destinos emergentes con menor afluencia
        - Estacionalizar estrategias de marketing por región
        - Invertir en infraestructura en departamentos con alto potencial
        """)
        
        st.write("**Resumen Estadístico Geográfico**")
        geo_stats = datos_geo[['Total_Visitantes', 'Promedio_Visitantes', 'Cantidad_Destinos']].describe()
        st.dataframe(geo_stats, use_container_width=True)

st.markdown("---")
st.markdown(
    "**Dashboard desarrollado para análisis de turismo en Colombia** | "
    "Datos: Registros turísticos nacionales | "
    "Última actualización: 2024"
)