# 🏢 Dashboard BPI - Pendientes por Formalizar

Dashboard interactivo para análisis de pendientes por formalizar en BPI.

## 🚀 Despliegue Rápido

1. **Accede al dashboard:** [https://bpi-dashboard.streamlit.app](https://bpi-dashboard.streamlit.app)
2. **Sube tu archivo Excel** (BPI.xlsx)
3. **Explora los resultados** automáticamente

## 📋 Requisitos del Archivo

Tu archivo Excel debe contener estas columnas:
- `App Status`
- `ESTATUS BANCO`
- `TEAM LIDER`
- `LIDER SWAT`
- `SEDE`
- `EJECUTIVO P`

## 🎯 Características

✅ **Análisis automático** al subir archivo  
✅ **KPIs en tiempo real**  
✅ **Gráficos interactivos** con Plotly  
✅ **Navegación jerárquica**: Team → Líder → Tienda → Promotor  
✅ **Exportación a Excel y HTML**  
✅ **Responsive** (funciona en móviles)  

## 📊 Métricas Analizadas

- Total de aprobaciones
- Pendientes por formalizar
- % Global pendiente
- Análisis por Team Líder
- Análisis por Líder SWAT
- Análisis por Tienda
- Análisis por Promotor
- Distribución por nivel de riesgo

## 🛠️ Desarrollo Local

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/bpi-dashboard.git

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar aplicación
streamlit run app.py
