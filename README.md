# 🏔️ Dashboard de Turismo en Colombia

Dashboard interactivo para análisis de datos turísticos en Colombia, desarrollado con Streamlit y Docker.

## 🚀 Características

- **3 secciones principales**: Contexto, Análisis Descriptivo, Georreferenciación
- **Visualizaciones interactivas**: Gráficos Plotly, mapas Folium, análisis estadístico
- **Filtros dinámicos**: Por temporada, tipo de destino, departamento
- **Dockerizado**: Fácil despliegue y reproducibilidad

## 🛠️ Tecnologías

- Python 3.9.23
- Streamlit
- Plotly & Folium
- Pandas & NumPy
- Docker

## 📊 Datos

- 200 registros de destinos turísticos
- 11 departamentos colombianos
- 4 tipos de destino: Montaña, Playa, Ciudad, Selva
- 3 temporadas: Alta, Media, Baja

## 🚀 Despliegue

### Local con Docker
```bash
docker build -t turismo-dashboard .
docker run -p 8501:8501 turismo-dashboard