import io
from datetime import datetime
from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="Visualizador de Hitos PTI",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Styling ----------
CUSTOM_CSS = """
<style>
    .main .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        max-width: 1440px;
    }
    .hero {
        background: linear-gradient(135deg, rgba(9,72,153,0.12), rgba(91,162,208,0.18));
        border: 1px solid rgba(9,72,153,0.12);
        padding: 1.3rem 1.4rem;
        border-radius: 18px;
        margin-bottom: 1rem;
    }
    .hero h1 {
        margin: 0;
        font-size: 2rem;
        color: #094899;
    }
    .hero p {
        margin: 0.35rem 0 0 0;
        color: #3a3a3a;
        font-size: 0.98rem;
    }
    .kpi-card {
        background: white;
        border: 1px solid rgba(9,72,153,0.10);
        border-radius: 16px;
        padding: 1rem 1rem 0.8rem 1rem;
        box-shadow: 0 8px 24px rgba(9,72,153,0.05);
    }
    .kpi-label {
        font-size: 0.85rem;
        color: #5a5a5a;
        margin-bottom: 0.2rem;
    }
    .kpi-value {
        font-size: 1.7rem;
        font-weight: 700;
        color: #094899;
        line-height: 1.1;
    }
    .small-note {
        color: #6b6b6b;
        font-size: 0.82rem;
    }
    .section-title {
        color: #094899;
        font-weight: 700;
        font-size: 1.15rem;
        margin-top: 0.35rem;
        margin-bottom: 0.55rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

DEFAULT_COLUMNS = [
    "id",
    "fase",
    "hito",
    "descripcion",
    "responsable",
    "estado",
    "prioridad",
    "inicio",
    "fin",
    "fecha_hito",
    "avance_pct",
    "tipo",
    "dependencias",
    "entregable",
    "riesgo",
    "observaciones",
]

DEFAULT_DATA = [
    [1, "Fase 0", "Kick-off", "Alineamiento inicial con contraparte", "Dirección Proyecto", "Completado", "Alta", "2026-03-18", "2026-03-20", "2026-03-20", 100, "Hito", "", "Acta de inicio", "Bajo", "Inicio formal"],
    [2, "Fase 1", "Ajuste metodológico", "Validación del plan de trabajo y marco metodológico", "Equipo Metodología", "En curso", "Alta", "2026-03-21", "2026-04-02", "2026-04-02", 70, "Tarea", "1", "Informe 0", "Medio", "Ajustes con contraparte"],
    [3, "Fase 1", "Línea base preliminar", "Compilación de fuentes secundarias y estructura de base territorial", "Analítica", "En curso", "Alta", "2026-03-25", "2026-04-15", "2026-04-15", 45, "Tarea", "2", "Base preliminar", "Medio", "Incluye scraping"],
    [4, "Fase 2", "Encuesta actores", "Aplicación de instrumentos cuantitativos a actores y empresas", "Participación", "Pendiente", "Alta", "2026-04-10", "2026-05-05", "2026-05-05", 0, "Tarea", "2,3", "Base encuestas", "Medio", ""],
    [5, "Fase 2", "Focus groups", "Sesiones de validación cualitativa por segmento", "Participación", "Pendiente", "Media", "2026-04-20", "2026-05-15", "2026-05-15", 0, "Tarea", "4", "Minutas grupos", "Medio", ""],
    [6, "Fase 3", "Sociograma territorial", "Construcción de red de actores y análisis relacional", "Gobernanza", "Pendiente", "Alta", "2026-05-01", "2026-05-20", "2026-05-20", 0, "Hito", "4,5", "Mapa de actores", "Medio", ""],
    [7, "Fase 4", "Priorización de brechas", "Sesión de priorización multicriterio", "Dirección Proyecto", "Pendiente", "Alta", "2026-05-18", "2026-05-28", "2026-05-28", 0, "Hito", "6", "Matriz de brechas", "Bajo", ""],
    [8, "Fase 5", "Cartera de iniciativas", "Diseño de cartera y quick wins", "Innovación", "Pendiente", "Alta", "2026-05-25", "2026-06-12", "2026-06-12", 0, "Tarea", "7", "Portafolio iniciativas", "Medio", ""],
    [9, "Fase 6", "Modelo de gestión territorial", "Definición de gobernanza, roles y seguimiento", "Gobernanza", "Pendiente", "Alta", "2026-06-01", "2026-06-20", "2026-06-20", 0, "Hito", "8", "Modelo de gestión", "Medio", ""],
    [10, "Cierre", "Informe final", "Entrega consolidada y presentación ejecutiva", "Dirección Proyecto", "Pendiente", "Alta", "2026-06-18", "2026-06-30", "2026-06-30", 0, "Entregable", "9", "Informe final", "Bajo", ""],
]

STATUS_ORDER = ["Pendiente", "En curso", "Completado", "Atrasado", "Bloqueado"]
STATUS_COLORS = {
    "Pendiente": "#94A3B8",
    "En curso": "#5BA2D0",
    "Completado": "#094899",
    "Atrasado": "#D97706",
    "Bloqueado": "#B42318",
}
PRIORITY_ORDER = ["Alta", "Media", "Baja"]


def load_default_data() -> pd.DataFrame:
    df = pd.DataFrame(DEFAULT_DATA, columns=DEFAULT_COLUMNS)
    return prepare_dataframe(df)


def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in DEFAULT_COLUMNS:
        if col not in df.columns:
            df[col] = None

    for col in ["inicio", "fin", "fecha_hito"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    if "avance_pct" in df.columns:
        df["avance_pct"] = pd.to_numeric(df["avance_pct"], errors="coerce").fillna(0).clip(0, 100)
    else:
        df["avance_pct"] = 0

    df["estado"] = df["estado"].fillna("Pendiente")
    df["fase"] = df["fase"].fillna("Sin fase")
    df["responsable"] = df["responsable"].fillna("Sin asignar")
    df["prioridad"] = df["prioridad"].fillna("Media")
    df["tipo"] = df["tipo"].fillna("Tarea")
    df["hito"] = df["hito"].fillna("Sin nombre")
    df["descripcion"] = df["descripcion"].fillna("")
    df["riesgo"] = df["riesgo"].fillna("No definido")
    df["duracion_dias"] = (df["fin"] - df["inicio"]).dt.days.fillna(0).astype(int) + 1
    df.loc[df["duracion_dias"] < 1, "duracion_dias"] = 1

    today = pd.Timestamp.today().normalize()
    overdue_mask = (
        df["estado"].isin(["Pendiente", "En curso"]) &
        df["fin"].notna() &
        (df["fin"] < today)
    )
    df.loc[overdue_mask, "estado"] = "Atrasado"

    df["estado"] = pd.Categorical(df["estado"], categories=STATUS_ORDER, ordered=True)
    df["prioridad"] = pd.Categorical(df["prioridad"], categories=PRIORITY_ORDER, ordered=True)

    # Para elementos tipo hito sin rango explícito, usar fecha_hito
    missing_range = df["inicio"].isna() & df["fecha_hito"].notna()
    df.loc[missing_range, "inicio"] = df.loc[missing_range, "fecha_hito"]
    missing_end = df["fin"].isna() & df["fecha_hito"].notna()
    df.loc[missing_end, "fin"] = df.loc[missing_end, "fecha_hito"]

    df["tooltip"] = (
        "<b>Fase:</b> " + df["fase"].astype(str) +
        "<br><b>Hito:</b> " + df["hito"].astype(str) +
        "<br><b>Responsable:</b> " + df["responsable"].astype(str) +
        "<br><b>Estado:</b> " + df["estado"].astype(str) +
        "<br><b>Avance:</b> " + df["avance_pct"].round(0).astype(int).astype(str) + "%" +
        "<br><b>Entregable:</b> " + df["entregable"].fillna("").astype(str)
    )
    return df


def read_uploaded_file(uploaded_file) -> pd.DataFrame:
    suffix = uploaded_file.name.lower().split(".")[-1]
    if suffix == "csv":
        df = pd.read_csv(uploaded_file)
    elif suffix in {"xlsx", "xls"}:
        df = pd.read_excel(uploaded_file)
    else:
        raise ValueError("Formato no soportado. Subir CSV o Excel.")
    return prepare_dataframe(df)


def to_excel_bytes(df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    export_df = df.copy()
    for c in ["inicio", "fin", "fecha_hito"]:
        if c in export_df.columns:
            export_df[c] = export_df[c].dt.strftime("%Y-%m-%d")
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="hitos")
    output.seek(0)
    return output.getvalue()


def build_gantt(df: pd.DataFrame) -> go.Figure:
    plot_df = df.dropna(subset=["inicio", "fin"]).copy()
    plot_df = plot_df.sort_values(["fase", "inicio", "prioridad", "hito"], ascending=[True, True, True, True])

    fig = px.timeline(
        plot_df,
        x_start="inicio",
        x_end="fin",
        y="hito",
        color="estado",
        color_discrete_map=STATUS_COLORS,
        hover_name="hito",
        hover_data={
            "fase": True,
            "responsable": True,
            "avance_pct": True,
            "inicio": True,
            "fin": True,
            "estado": True,
            "hito": False,
        },
        custom_data=["tipo", "avance_pct", "fecha_hito", "descripcion"],
    )
    fig.update_yaxes(categoryorder="array", categoryarray=plot_df["hito"].tolist(), title="")
    fig.update_xaxes(title="Calendario", showgrid=True, gridcolor="rgba(140,140,140,0.12)")
    fig.update_layout(
        height=max(540, 38 * len(plot_df) + 180),
        margin=dict(l=10, r=10, t=20, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        legend_title_text="Estado",
        bargap=0.35,
    )

    # Marcar hitos visualmente con un diamante si son de un solo día o tipo hito
    milestone_df = plot_df[
        (plot_df["tipo"].astype(str).str.lower().isin(["hito", "entregable"])) |
        (plot_df["inicio"].dt.normalize() == plot_df["fin"].dt.normalize())
    ].copy()
    if not milestone_df.empty:
        fig.add_trace(
            go.Scatter(
                x=milestone_df["fin"],
                y=milestone_df["hito"],
                mode="markers",
                marker=dict(symbol="diamond", size=12, color="#094899", line=dict(width=1, color="white")),
                name="Hitos",
                hovertemplate="<b>%{y}</b><br>Fecha: %{x|%d-%m-%Y}<extra></extra>",
            )
        )

    return fig


def build_phase_progress(df: pd.DataFrame) -> go.Figure:
    phase_df = (
        df.groupby("fase", as_index=False)
        .agg(avance_promedio=("avance_pct", "mean"), hitos=("hito", "count"))
        .sort_values("avance_promedio", ascending=True)
    )
    fig = px.bar(
        phase_df,
        x="avance_promedio",
        y="fase",
        orientation="h",
        text=phase_df["avance_promedio"].round(0).astype(int).astype(str) + "%",
    )
    fig.update_traces(marker_color="#094899", textposition="outside")
    fig.update_layout(
        height=max(320, 42 * len(phase_df) + 120),
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="Avance promedio",
        yaxis_title="",
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=True, gridcolor="rgba(140,140,140,0.12)")
    return fig


def build_status_donut(df: pd.DataFrame) -> go.Figure:
    status_df = (
        df.assign(estado=df["estado"].astype(str))
        .groupby("estado", as_index=False)
        .agg(total=("hito", "count"))
    )
    colors = [STATUS_COLORS.get(s, "#CBD5E1") for s in status_df["estado"]]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=status_df["estado"],
                values=status_df["total"],
                hole=0.60,
                marker=dict(colors=colors),
                textinfo="label+percent",
            )
        ]
    )
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="white")
    return fig


def build_upcoming_milestones(df: pd.DataFrame) -> pd.DataFrame:
    today = pd.Timestamp.today().normalize()
    milestone_df = df.copy()
    milestone_df["fecha_referencia"] = milestone_df["fecha_hito"].fillna(milestone_df["fin"]).fillna(milestone_df["inicio"])
    milestone_df = milestone_df[milestone_df["fecha_referencia"].notna()].copy()
    milestone_df["dias_restantes"] = (milestone_df["fecha_referencia"].dt.normalize() - today).dt.days
    return milestone_df.sort_values(["dias_restantes", "prioridad", "fecha_referencia"]).head(10)


def render_kpi(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class='kpi-card'>
            <div class='kpi-label'>{label}</div>
            <div class='kpi-value'>{value}</div>
            <div class='small-note'>{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def download_template_buttons() -> None:
    template_df = pd.DataFrame(DEFAULT_DATA, columns=DEFAULT_COLUMNS)
    csv_bytes = template_df.to_csv(index=False).encode("utf-8-sig")
    xlsx_bytes = to_excel_bytes(prepare_dataframe(template_df))

    st.download_button(
        "⬇️ Descargar plantilla CSV",
        data=csv_bytes,
        file_name="plantilla_hitos_pti.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.download_button(
        "⬇️ Descargar plantilla Excel",
        data=xlsx_bytes,
        file_name="plantilla_hitos_pti.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )


# ---------- Sidebar ----------
st.sidebar.title("Configuración")
mode = st.sidebar.radio(
    "Fuente de datos",
    ["Usar demo", "Subir archivo"],
    index=0,
)

with st.sidebar.expander("Formato esperado", expanded=False):
    st.write(
        "Columnas recomendadas: " + ", ".join(DEFAULT_COLUMNS)
    )
    st.caption("Las fechas deben venir en formato YYYY-MM-DD.")

uploaded_file: Optional[st.runtime.uploaded_file_manager.UploadedFile] = None
if mode == "Subir archivo":
    uploaded_file = st.sidebar.file_uploader("Subir CSV o Excel", type=["csv", "xlsx", "xls"])

if mode == "Subir archivo" and uploaded_file is not None:
    try:
        df = read_uploaded_file(uploaded_file)
        source_label = f"Archivo cargado: {uploaded_file.name}"
    except Exception as exc:
        st.sidebar.error(f"No fue posible leer el archivo: {exc}")
        df = load_default_data()
        source_label = "Demo por fallback"
else:
    df = load_default_data()
    source_label = "Dataset demo integrado"

# Filters
st.sidebar.markdown("---")
phase_options = sorted(df["fase"].astype(str).unique().tolist())
status_options = [s for s in STATUS_ORDER if s in df["estado"].astype(str).unique().tolist()]
responsible_options = sorted(df["responsable"].astype(str).unique().tolist())

selected_phases = st.sidebar.multiselect("Fases", phase_options, default=phase_options)
selected_status = st.sidebar.multiselect("Estados", status_options, default=status_options)
selected_responsibles = st.sidebar.multiselect("Responsables", responsible_options, default=responsible_options)
show_only_milestones = st.sidebar.checkbox("Mostrar solo hitos/entregables", value=False)

filtered_df = df[
    df["fase"].astype(str).isin(selected_phases) &
    df["estado"].astype(str).isin(selected_status) &
    df["responsable"].astype(str).isin(selected_responsibles)
].copy()

if show_only_milestones:
    filtered_df = filtered_df[filtered_df["tipo"].astype(str).str.lower().isin(["hito", "entregable"])]

# ---------- Page ----------
st.markdown(
    f"""
    <div class='hero'>
        <h1>Visualizador Dinámico de Hitos y Gantt</h1>
        <p>Panel ejecutivo para seguimiento de hitos, fases, responsables, entregables y avance del proyecto. Fuente activa: <b>{source_label}</b>.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col_a, col_b, col_c, col_d = st.columns(4)
total_items = len(filtered_df)
completed = int((filtered_df["estado"].astype(str) == "Completado").sum())
in_progress = int((filtered_df["estado"].astype(str) == "En curso").sum())
overdue = int((filtered_df["estado"].astype(str) == "Atrasado").sum())
avg_progress = f"{filtered_df['avance_pct'].mean():.0f}%" if total_items else "0%"

with col_a:
    render_kpi("Total hitos / tareas", str(total_items), "Elementos visibles según filtros")
with col_b:
    render_kpi("Avance promedio", avg_progress, "Promedio simple del avance declarado")
with col_c:
    render_kpi("En curso", str(in_progress), "Seguimiento activo")
with col_d:
    render_kpi("Atrasados", str(overdue), "Cierre programado vencido")

st.markdown("<div class='section-title'>Cronograma Gantt</div>", unsafe_allow_html=True)
if filtered_df.empty:
    st.warning("No hay registros para mostrar con los filtros actuales.")
else:
    gantt_fig = build_gantt(filtered_df)
    st.plotly_chart(gantt_fig, use_container_width=True)

left, right = st.columns([1.15, 0.85])
with left:
    st.markdown("<div class='section-title'>Avance por fase</div>", unsafe_allow_html=True)
    st.plotly_chart(build_phase_progress(filtered_df), use_container_width=True)
with right:
    st.markdown("<div class='section-title'>Distribución por estado</div>", unsafe_allow_html=True)
    st.plotly_chart(build_status_donut(filtered_df), use_container_width=True)

st.markdown("<div class='section-title'>Próximos hitos críticos</div>", unsafe_allow_html=True)
upcoming = build_upcoming_milestones(filtered_df)
if upcoming.empty:
    st.info("No existen hitos con fecha identificable en la selección actual.")
else:
    upcoming_display = upcoming[[
        "fase", "hito", "responsable", "estado", "prioridad", "fecha_referencia", "dias_restantes", "entregable", "riesgo"
    ]].copy()
    upcoming_display = upcoming_display.rename(columns={
        "fase": "Fase",
        "hito": "Hito",
        "responsable": "Responsable",
        "estado": "Estado",
        "prioridad": "Prioridad",
        "fecha_referencia": "Fecha",
        "dias_restantes": "Días restantes",
        "entregable": "Entregable",
        "riesgo": "Riesgo",
    })
    st.dataframe(upcoming_display, use_container_width=True, hide_index=True)

st.markdown("<div class='section-title'>Detalle filtrado</div>", unsafe_allow_html=True)
detail_cols = [
    "id", "fase", "hito", "descripcion", "responsable", "estado", "prioridad",
    "inicio", "fin", "fecha_hito", "avance_pct", "tipo", "dependencias",
    "entregable", "riesgo", "observaciones"
]
show_df = filtered_df[detail_cols].copy()
for c in ["inicio", "fin", "fecha_hito"]:
    show_df[c] = show_df[c].dt.strftime("%Y-%m-%d")

st.dataframe(show_df, use_container_width=True, hide_index=True)

export_col1, export_col2, export_col3 = st.columns(3)
with export_col1:
    st.download_button(
        "⬇️ Descargar vista en CSV",
        data=show_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="hitos_filtrados.csv",
        mime="text/csv",
        use_container_width=True,
    )
with export_col2:
    st.download_button(
        "⬇️ Descargar vista en Excel",
        data=to_excel_bytes(filtered_df),
        file_name="hitos_filtrados.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
with export_col3:
    download_template_buttons()

with st.expander("Cómo usar este visualizador", expanded=False):
    st.markdown(
        """
        1. Cargar un archivo CSV o Excel con el esquema sugerido.
        2. Filtrar por fase, estado o responsable desde la barra lateral.
        3. Revisar el Gantt, la carga por fase y los hitos críticos.
        4. Exportar la vista filtrada para comités, seguimiento o reportabilidad.
        5. Usar la plantilla integrada cuando se quiera estandarizar captura de hitos.
        """
    )

st.caption(
    "Sugerencia de uso en Streamlit Cloud: subir este repositorio a GitHub y desplegar la app con Python 3.11."
)
