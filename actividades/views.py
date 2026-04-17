from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticated
from .models import Actividad
from .serializers import ActividadSerializer # Asegúrate de tener este archivo creado

class ActividadListCreateView(generics.ListCreateAPIView):
    # Habilitamos el queryset y el serializer
    queryset = Actividad.objects.select_related('disciplina', 'instructor_responsable').all()
    serializer_class = ActividadSerializer
    
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['titulo', 'tipo', 'estado']

class ActividadDetailView(generics.RetrieveUpdateDestroyAPIView):
    # Habilitamos el queryset y el serializer
    queryset = Actividad.objects.all()
    serializer_class = ActividadSerializer
    
    permission_classes = [IsAuthenticated]