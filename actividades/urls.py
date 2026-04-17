from django.urls import path
from .views import ActividadListCreateView, ActividadDetailView

urlpatterns = [
    path('', ActividadListCreateView.as_view()),
    path('<int:pk>/', ActividadDetailView.as_view()),
]