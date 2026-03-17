# Visualizador Dinámico de Hitos y Gantt para Streamlit

Aplicación en Streamlit para visualizar hitos, tareas, entregables y cronogramas tipo Gantt con foco ejecutivo. Está pensada para proyectos PTI, consultorías, PMO, seguimiento interno y reportabilidad hacia contrapartes.

## Qué incluye

- Gantt interactivo con filtros por fase, estado y responsable.
- Tarjetas KPI con total de hitos, avance promedio, elementos en curso y atrasados.
- Gráfico de avance por fase.
- Gráfico de distribución por estado.
- Tabla de próximos hitos críticos.
- Tabla de detalle filtrado.
- Exportación a CSV y Excel.
- Plantilla descargable para carga de datos.
- Dataset demo integrado para probar la app sin archivos externos.

## Estructura del repositorio

```bash
.
├── app.py
├── requirements.txt
└── README.md
```

## Instalación local

```bash
python -m venv .venv
source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
streamlit run app.py
```

En Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Despliegue en Streamlit Cloud

1. Subir estos archivos a un repositorio en GitHub.
2. Entrar a Streamlit Cloud.
3. Crear una nueva app conectada al repositorio.
4. Seleccionar `app.py` como archivo principal.
5. Desplegar.

## Formato esperado de datos

La app admite `CSV`, `XLSX` o `XLS`.

Columnas recomendadas:

| Columna | Descripción |
|---|---|
| id | Identificador único |
| fase | Fase o bloque del proyecto |
| hito | Nombre corto del hito o tarea |
| descripcion | Descripción breve |
| responsable | Dueño o responsable |
| estado | Pendiente, En curso, Completado, Atrasado o Bloqueado |
| prioridad | Alta, Media o Baja |
| inicio | Fecha de inicio en formato YYYY-MM-DD |
| fin | Fecha de término en formato YYYY-MM-DD |
| fecha_hito | Fecha puntual del hito, si aplica |
| avance_pct | Avance de 0 a 100 |
| tipo | Hito, Tarea, Entregable u otro |
| dependencias | IDs o referencias de dependencia |
| entregable | Entregable asociado |
| riesgo | Bajo, Medio, Alto o libre |
| observaciones | Comentarios adicionales |

La aplicación completará columnas faltantes con valores por defecto para no romper el flujo, aunque lo ideal es mantener el esquema completo.

## Ejemplo de fila

```csv
id,fase,hito,descripcion,responsable,estado,prioridad,inicio,fin,fecha_hito,avance_pct,tipo,dependencias,entregable,riesgo,observaciones
1,Fase 0,Kick-off,Alineamiento inicial,Dirección Proyecto,Completado,Alta,2026-03-18,2026-03-20,2026-03-20,100,Hito,,Acta de inicio,Bajo,Inicio formal
```

## Recomendaciones de uso

- Usar una fila por tarea, hito o entregable.
- Mantener fechas consistentes.
- No dejar `avance_pct` vacío cuando exista seguimiento real.
- Identificar con `tipo = Hito` los puntos de control relevantes.
- Usar nombres de fase homogéneos para una mejor lectura gráfica.

## Adaptaciones recomendadas

Esta base puede extenderse fácilmente para:

- ruta crítica;
- semáforo de riesgos;
- control presupuestario;
- vista por responsable;
- integración con Google Sheets o una API;
- tablero de comité con autenticación.

## Licencia de uso interno

Uso editable para proyectos internos, clientes, consultorías y seguimiento ejecutivo.
