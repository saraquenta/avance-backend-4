from django.urls import path
# Importamos include por si el proyecto escala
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
)

# Definir el namespace ayuda a evitar conflictos con otras apps
app_name = 'evaluaciones'

urlpatterns = [
    # Gestión de Evaluaciones
    path('', EvaluacionListView.as_view(), name='evaluaciones-list'),
    path('crear/', CrearEvaluacionView.as_view(), name='evaluaciones-crear'),
    path('<int:pk>/', EvaluacionDetailView.as_view(), name='evaluaciones-detail'),
    
    # Categorías y Configuración
    path('categorias/', CategoriasView.as_view(), name='categorias-list'),
    
    # Dashboard y Estadísticas
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
    
    # Análisis de Competencias (Machine Learning / Rendimiento)
    path('competencias/<int:pk>/', CompetenciasPersonalView.as_view(), name='competencias-personal'),
    
    # Reportes en PDF
    path('reporte/individual/<int:pk>/', ReporteIndividualView.as_view(), name='reporte-individual'),
    path('reporte/general/', ReporteGeneralView.as_view(), name='reporte-general'),
    
    # API Externa (Clima - Contexto para entrenamientos en exteriores)
    path('clima-bolivia/', ClimaBoliviaView.as_view(), name='clima-bolivia'),
    
]