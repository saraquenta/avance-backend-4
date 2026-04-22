from django.urls import path
from .views import (
    CategoriasView,
    EvaluacionListView,
    CrearEvaluacionView,
    EvaluacionDetailView,
    DashboardStatsView,
    ReporteIndividualView,
    ReporteGeneralView,
    ClimaBoliviaView,
    CompetenciasPersonalView,
    # ── Sprint 4 ──────────────────────────────
    HistorialProgresoView,
    TecnicasMultimediaView,
    MetaDashboardView,
    VistaVistoMultimediaView,
)

app_name = 'evaluaciones'

urlpatterns = [
    path('', EvaluacionListView.as_view(), name='evaluaciones-list'),
    path('crear/', CrearEvaluacionView.as_view(), name='evaluaciones-crear'),
    path('<int:pk>/', EvaluacionDetailView.as_view(), name='evaluaciones-detail'),
    path('categorias/', CategoriasView.as_view(), name='categorias-list'),
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
    path('competencias/<int:pk>/', CompetenciasPersonalView.as_view(), name='competencias-personal'),
    path('reporte/individual/<int:pk>/', ReporteIndividualView.as_view(), name='reporte-individual'),
    path('reporte/general/', ReporteGeneralView.as_view(), name='reporte-general'),
    path('clima-bolivia/', ClimaBoliviaView.as_view(), name='clima-bolivia'),

    path('historial/<int:pk>/', HistorialProgresoView.as_view(), name='historial-progreso'),
    path('tecnicas-multimedia/<int:pk>/', TecnicasMultimediaView.as_view(), name='tecnicas-multimedia'),
    path('meta/', MetaDashboardView.as_view(), name='meta-dashboard'),
    path('multimedia/visto/', VistaVistoMultimediaView.as_view(), name='multimedia-visto'),
]