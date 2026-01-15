import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import io
import warnings
warnings.filterwarnings('ignore')

# Configuración de la página
st.set_page_config(
    page_title="Dashboard BPI - Pendientes por Formalizar",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título principal
st.markdown("""
<style>
    .main-title {
        font-size: 2.8rem;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .main-subtitle {
        font-size: 1.2rem;
        color: #7f8c8d;
        text-align: center;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-title">🏢 Dashboard BPI - Pendientes por Formalizar</h1>', unsafe_allow_html=True)
st.markdown('<p class="main-subtitle">Sube tu archivo Excel y genera análisis automático de pendientes</p>', unsafe_allow_html=True)

# Barra lateral
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2092/2092655.png", width=100)
    st.title("Instrucciones")
    st.markdown("""
    1. **Sube** tu archivo Excel
    2. **Espera** el procesamiento automático
    3. **Explora** el dashboard interactivo
    
    ### Columnas requeridas:
    - `App Status`
    - `ESTATUS BANCO`
    - `TEAM LIDER`
    - `LIDER SWAT`
    - `SEDE`
    - `EJECUTIVO P`
    """)
    
    st.markdown("---")
    st.markdown("### 📊 Información del Sistema")
    st.info("""
    **Versión:** 1.0.0
    **Última actualización:** {}
    """.format(datetime.now().strftime("%d/%m/%Y")))
    
    st.markdown("---")
    st.markdown("### 📞 Soporte")
    st.caption("Para soporte técnico, contacta al equipo de análisis de datos.")

# Función para procesar el archivo
@st.cache_data
def procesar_archivo(uploaded_file):
    """Procesa el archivo Excel subido"""
    
    try:
        # Leer el archivo Excel
        df = pd.read_excel(uploaded_file)
        
        # Verificar columnas necesarias
        required_columns = ['App Status', 'ESTATUS BANCO', 'TEAM LIDER', 'LIDER SWAT', 'SEDE', 'EJECUTIVO P']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return {'error': f"Faltan columnas: {missing_columns}"}
        
        # Limpiar datos
        for col in required_columns:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace('nan', 'NO ESPECIFICADO')
        
        # Filtrar estados
        status_filtrados = ['APM_PostBureau_Approve', 'APM_Recommended_Approve', 'Aprobada']
        df_filtrado = df[df['App Status'].isin(status_filtrados)].copy()
        
        # Crear columnas calculadas
        df_filtrado['APROBADA_TOTAL'] = 1
        df_filtrado['PENDIENTE_FORMALIZAR'] = df_filtrado['ESTATUS BANCO'].apply(
            lambda x: 1 if x == 'PENDIENTE FORMALIZAR' else 0
        )
        
        # Análisis por Team Líder
        analisis_team = df_filtrado.groupby('TEAM LIDER').agg({
            'APROBADA_TOTAL': 'sum',
            'PENDIENTE_FORMALIZAR': 'sum'
        }).reset_index()
        
        analisis_team['PORCENTAJE_PENDIENTE'] = (analisis_team['PENDIENTE_FORMALIZAR'] / 
                                                analisis_team['APROBADA_TOTAL'] * 100).round(2)
        analisis_team = analisis_team.sort_values('PORCENTAJE_PENDIENTE', ascending=False)
        
        # Análisis por Líder SWAT
        analisis_lider = df_filtrado.groupby(['TEAM LIDER', 'LIDER SWAT']).agg({
            'APROBADA_TOTAL': 'sum',
            'PENDIENTE_FORMALIZAR': 'sum'
        }).reset_index()
        analisis_lider['PORCENTAJE_PENDIENTE'] = (analisis_lider['PENDIENTE_FORMALIZAR'] / 
                                                 analisis_lider['APROBADA_TOTAL'] * 100).round(2)
        
        # Análisis por Sede
        analisis_sede = df_filtrado.groupby(['TEAM LIDER', 'LIDER SWAT', 'SEDE']).agg({
            'APROBADA_TOTAL': 'sum',
            'PENDIENTE_FORMALIZAR': 'sum'
        }).reset_index()
        analisis_sede['PORCENTAJE_PENDIENTE'] = (analisis_sede['PENDIENTE_FORMALIZAR'] / 
                                                analisis_sede['APROBADA_TOTAL'] * 100).round(2)
        
        # Análisis por Promotor
        analisis_promotor = df_filtrado.groupby(['TEAM LIDER', 'LIDER SWAT', 'SEDE', 'EJECUTIVO P']).agg({
            'APROBADA_TOTAL': 'sum',
            'PENDIENTE_FORMALIZAR': 'sum'
        }).reset_index()
        analisis_promotor['PORCENTAJE_PENDIENTE'] = (analisis_promotor['PENDIENTE_FORMALIZAR'] / 
                                                   analisis_promotor['APROBADA_TOTAL'] * 100).round(2)
        
        return {
            'success': True,
            'df_filtrado': df_filtrado,
            'analisis_team': analisis_team,
            'analisis_lider': analisis_lider,
            'analisis_sede': analisis_sede,
            'analisis_promotor': analisis_promotor,
            'summary': {
                'total_aprobaciones': len(df_filtrado),
                'pendientes': int(df_filtrado['PENDIENTE_FORMALIZAR'].sum()),
                'porcentaje_global': (df_filtrado['PENDIENTE_FORMALIZAR'].sum() / len(df_filtrado) * 100).round(2),
                'teams': df_filtrado['TEAM LIDER'].nunique(),
                'lideres': df_filtrado['LIDER SWAT'].nunique(),
                'tiendas': df_filtrado['SEDE'].nunique(),
                'promotores': df_filtrado['EJECUTIVO P'].nunique()
            }
        }
        
    except Exception as e:
        return {'error': str(e)}

# Función para determinar estado
def determinar_estado(porcentaje):
    if porcentaje > 7:
        return ("CRÍTICO", "#e74c3c", "🔴")
    elif porcentaje > 5:
        return ("ALERTA", "#f39c12", "🟡")
    elif porcentaje > 1:
        return ("ACEPTABLE", "#27ae60", "🟢")
    else:
        return ("EXCELENTE", "#3498db", "🔵")

# Área principal - Subida de archivo
st.markdown("### 📁 Subir Archivo Excel")
uploaded_file = st.file_uploader("Selecciona tu archivo BPI.xlsx", type=['xlsx', 'xls'], 
                                 help="Asegúrate de que el archivo tenga las columnas requeridas")

if uploaded_file is not None:
    # Procesar archivo
    with st.spinner("Procesando archivo..."):
        resultados = procesar_archivo(uploaded_file)
    
    if 'error' in resultados:
        st.error(f"❌ **Error:** {resultados['error']}")
        st.info("""
        **Posibles soluciones:**
        1. Verifica que el archivo tenga las columnas requeridas
        2. Asegúrate de que el archivo no esté dañado
        3. Verifica que esté en formato Excel (.xlsx o .xls)
        """)
    else:
        st.success("✅ **Archivo procesado exitosamente**")
        
        # Extraer datos
        df_filtrado = resultados['df_filtrado']
        analisis_team = resultados['analisis_team']
        summary = resultados['summary']
        
        # ============ KPIs ============
        st.markdown("---")
        st.markdown("## 📊 KPIs Principales")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Aprobaciones",
                value=f"{summary['total_aprobaciones']:,}",
                delta=None
            )
        
        with col2:
            st.metric(
                label="Pendientes Formalizar",
                value=f"{summary['pendientes']:,}",
                delta=None
            )
        
        with col3:
            st.metric(
                label="% Global Pendiente",
                value=f"{summary['porcentaje_global']}%",
                delta=None,
                delta_color="inverse"
            )
        
        with col4:
            st.metric(
                label="Promotores Analizados",
                value=f"{summary['promotores']:,}",
                delta=None
            )
        
        # ============ GRÁFICAS ============
        st.markdown("---")
        st.markdown("## 📈 Visualizaciones")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gráfico de barras - Top Teams
            fig1 = px.bar(
                analisis_team.head(15),
                x='TEAM LIDER',
                y='PORCENTAJE_PENDIENTE',
                title='🔝 Top 15 Teams - % Pendiente',
                color='PORCENTAJE_PENDIENTE',
                color_continuous_scale='RdYlGn_r',
                text='PORCENTAJE_PENDIENTE',
                labels={'PORCENTAJE_PENDIENTE': '% Pendiente', 'TEAM LIDER': 'Team Líder'}
            )
            fig1.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
            fig1.update_layout(xaxis_tickangle=45, height=450)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Gráfico de dispersión
            fig2 = px.scatter(
                analisis_team,
                x='APROBADA_TOTAL',
                y='PORCENTAJE_PENDIENTE',
                size='APROBADA_TOTAL',
                color='PORCENTAJE_PENDIENTE',
                hover_name='TEAM LIDER',
                title='🎯 Análisis de Dispersión',
                labels={'APROBADA_TOTAL': 'Total Aprobado', 'PORCENTAJE_PENDIENTE': '% Pendiente'},
                color_continuous_scale='RdYlGn_r',
                size_max=40
            )
            fig2.add_hline(y=5, line_dash="dash", line_color="red", 
                          annotation_text="Umbral Crítico: 5%")
            st.plotly_chart(fig2, use_container_width=True)
        
        # ============ TABLA DE RESULTADOS ============
        st.markdown("---")
        st.markdown("## 📋 Ranking de Teams Líder")
        
        # Crear tabla con estilos
        tabla_display = analisis_team.copy()
        tabla_display['ESTADO'] = tabla_display['PORCENTAJE_PENDIENTE'].apply(
            lambda x: f"<span style='color:{determinar_estado(x)[1]}; font-weight:bold;'>{determinar_estado(x)[0]}</span>"
        )
        tabla_display['POSICIÓN'] = range(1, len(tabla_display) + 1)
        
        # Mostrar tabla
        st.markdown(tabla_display[['POSICIÓN', 'TEAM LIDER', 'APROBADA_TOTAL', 
                                  'PENDIENTE_FORMALIZAR', 'PORCENTAJE_PENDIENTE', 'ESTADO']].to_html(
            escape=False, index=False
        ), unsafe_allow_html=True)
        
        # ============ NAVEGACIÓN JERÁRQUICA ============
        st.markdown("---")
        st.markdown("## 🔍 Navegación Jerárquica")
        
        col_sel1, col_sel2 = st.columns(2)
        
        with col_sel1:
            # Seleccionar Team Líder
            team_seleccionado = st.selectbox(
                "**Selecciona un Team Líder:**",
                options=[''] + sorted(df_filtrado['TEAM LIDER'].unique().tolist())
            )
        
        if team_seleccionado:
            # Mostrar datos del team seleccionado
            team_data = analisis_team[analisis_team['TEAM LIDER'] == team_seleccionado]
            
            if not team_data.empty:
                team_data = team_data.iloc[0]
                
                st.markdown(f"### 📊 **Team Líder:** {team_seleccionado}")
                
                col_t1, col_t2, col_t3 = st.columns(3)
                with col_t1:
                    st.metric("Total Aprobado", f"{int(team_data['APROBADA_TOTAL']):,}")
                with col_t2:
                    st.metric("Pendientes", f"{int(team_data['PENDIENTE_FORMALIZAR']):,}")
                with col_t3:
                    estado_color = determinar_estado(team_data['PORCENTAJE_PENDIENTE'])[1]
                    st.markdown(f"""
                    <div style='text-align: center;'>
                        <div style='font-size: 2em; font-weight: bold; color: {estado_color};'>
                            {team_data['PORCENTAJE_PENDIENTE']}%
                        </div>
                        <div style='color: #666;'>% Pendiente</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Mostrar líderes SWAT de este team
                st.markdown("#### 👥 Líderes SWAT de este Team")
                
                lideres_team = analisis_lider[analisis_lider['TEAM LIDER'] == team_seleccionado]
                
                if not lideres_team.empty:
                    for _, lider in lideres_team.iterrows():
                        with st.expander(f"**{lider['LIDER SWAT']}** - {lider['PORCENTAJE_PENDIENTE']}% pendiente"):
                            col_l1, col_l2, col_l3 = st.columns(3)
                            with col_l1:
                                st.metric("Total", f"{int(lider['APROBADA_TOTAL']):,}")
                            with col_l2:
                                st.metric("Pendientes", f"{int(lider['PENDIENTE_FORMALIZAR']):,}")
                            with col_l3:
                                st.metric("% Pendiente", f"{lider['PORCENTAJE_PENDIENTE']}%")
                            
                            # Mostrar tiendas
                            tiendas_lider = analisis_sede[
                                (analisis_sede['TEAM LIDER'] == team_seleccionado) &
                                (analisis_sede['LIDER SWAT'] == lider['LIDER SWAT'])
                            ]
                            
                            if not tiendas_lider.empty:
                                st.markdown("**🏪 Tiendas:**")
                                for _, tienda in tiendas_lider.iterrows():
                                    st.markdown(f"- **{tienda['SEDE']}**: {tienda['PORCENTAJE_PENDIENTE']}% pendiente")
        
        # ============ ESTADÍSTICAS AVANZADAS ============
        with st.expander("📊 **Ver Estadísticas Detalladas**"):
            st.markdown("### 📈 Estadísticas de Promotores")
            
            promotor_stats = analisis_promotor['PORCENTAJE_PENDIENTE'].describe()
            
            col_s1, col_s2, col_s3, col_s4 = st.columns(4)
            with col_s1:
                st.metric("Promedio", f"{promotor_stats['mean']:.2f}%")
            with col_s2:
                st.metric("Máximo", f"{promotor_stats['max']:.2f}%")
            with col_s3:
                st.metric("Mínimo", f"{promotor_stats['min']:.2f}%")
            with col_s4:
                st.metric("Mediana", f"{promotor_stats['50%']:.2f}%")
            
            # Distribución
            st.markdown("#### Distribución de Promotores")
            
            promotores_criticos = len(analisis_promotor[analisis_promotor['PORCENTAJE_PENDIENTE'] > 5])
            promotores_alerta = len(analisis_promotor[
                (analisis_promotor['PORCENTAJE_PENDIENTE'] > 3) & 
                (analisis_promotor['PORCENTAJE_PENDIENTE'] <= 5)
            ])
            promotores_aceptables = len(analisis_promotor[
                (analisis_promotor['PORCENTAJE_PENDIENTE'] > 1) & 
                (analisis_promotor['PORCENTAJE_PENDIENTE'] <= 3)
            ])
            promotores_excelentes = len(analisis_promotor[analisis_promotor['PORCENTAJE_PENDIENTE'] <= 1])
            
            fig_pie = px.pie(
                names=['Críticos (>5%)', 'Alerta (3-5%)', 'Aceptables (1-3%)', 'Excelentes (≤1%)'],
                values=[promotores_criticos, promotores_alerta, promotores_aceptables, promotores_excelentes],
                title='Distribución de Promotores por Nivel',
                color_discrete_sequence=['#e74c3c', '#f39c12', '#27ae60', '#3498db']
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        # ============ DESCARGAR RESULTADOS ============
        st.markdown("---")
        st.markdown("## 📥 Exportar Resultados")
        
        col_d1, col_d2 = st.columns(2)
        
        with col_d1:
            # Exportar a Excel
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df_filtrado.to_excel(writer, sheet_name='Datos_Filtrados', index=False)
                analisis_team.to_excel(writer, sheet_name='Analisis_Team', index=False)
                analisis_lider.to_excel(writer, sheet_name='Analisis_Lider', index=False)
                analisis_promotor.to_excel(writer, sheet_name='Analisis_Promotor', index=False)
            
            st.download_button(
                label="📊 Descargar Excel Completo",
                data=output.getvalue(),
                file_name=f"reporte_bpi_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        
        with col_d2:
            # Generar reporte HTML
            html_simple = f"""
            <html>
            <head><title>Reporte BPI</title></head>
            <body>
                <h1>Reporte BPI - {datetime.now().strftime('%Y-%m-%d')}</h1>
                <p>Total aprobaciones: {summary['total_aprobaciones']:,}</p>
                <p>Pendientes: {summary['pendientes']:,}</p>
                <p>% Global: {summary['porcentaje_global']}%</p>
            </body>
            </html>
            """
            
            st.download_button(
                label="🌐 Descargar Reporte HTML",
                data=html_simple,
                file_name=f"reporte_bpi_{datetime.now().strftime('%Y%m%d')}.html",
                mime="text/html",
                use_container_width=True
            )

else:
    # Mostrar estado inicial
    st.info("👆 **Por favor, sube un archivo Excel para comenzar el análisis.**")
    
    # Ejemplo de datos
    with st.expander("📋 **Ver ejemplo de estructura del archivo**"):
        st.markdown("""
        Tu archivo debe tener esta estructura:
        
        | App Status | ESTATUS BANCO | TEAM LIDER | LIDER SWAT | SEDE | EJECUTIVO P |
        |------------|---------------|------------|------------|------|-------------|
        | APM_PostBureau_Approve | PENDIENTE FORMALIZAR | Team_A | Lider_1 | Tienda_1 | Promotor_X |
        | APM_Recommended_Approve | FORMALIZADO | Team_B | Lider_2 | Tienda_2 | Promotor_Y |
        | Aprobada | PENDIENTE FORMALIZAR | Team_C | Lider_3 | Tienda_3 | Promotor_Z |
        
        **Nota:** Se filtrarán automáticamente solo los registros con App Status en:
        - APM_PostBureau_Approve
        - APM_Recommended_Approve
        - Aprobada
        """)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #7f8c8d;'>
        <p>🏢 <strong>Dashboard BPI - Pendientes por Formalizar</strong></p>
        <p>Generado automáticamente • Versión 1.0.0 • {}</p>
    </div>
    """.format(datetime.now().strftime('%d/%m/%Y %H:%M:%S')),
    unsafe_allow_html=True
)
