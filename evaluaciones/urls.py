from django.urls import path
from .views import (
    CategoriasView, 
    EvaluacionListView, 
    CrearEvaluacionView,
    EvaluacionDetailView, 
    DashboardStatsView,
    ReporteIndividualView, 
    ReporteGeneralView,
    ClimaBoliviaView
)

urlpatterns = [
    # Gestión de Evaluaciones
    path('', EvaluacionListView.as_view(), name='evaluaciones-list'),
    path('crear/', CrearEvaluacionView.as_view(), name='evaluaciones-crear'),
    path('<int:pk>/', EvaluacionDetailView.as_view(), name='evaluaciones-detail'),
    
    # Categorías y Configuración
    path('categorias/', CategoriasView.as_view(), name='categorias-list'),
    
    # Dashboard y Estadísticas
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
    
    # Reportes en PDF
    path('reporte/individual/<int:pk>/', ReporteIndividualView.as_view(), name='reporte-individual'),
    path('reporte/general/', ReporteGeneralView.as_view(), name='reporte-general'),
    
   
    path('clima-bolivia/', ClimaBoliviaView.as_view(), name='clima-bolivia'),
]