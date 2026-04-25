from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Panel de administración de Django
    path('admin/', admin.site.urls),

    # Endpoints de la API
    path('api/auth/',         include('usuarios.urls')),
    path('api/personal/',     include('personal.urls')),
    path('api/evaluaciones/', include('evaluaciones.urls')),
    path('api/disciplinas/',  include('disciplinas.urls')),
    path('api/meritos/',      include('meritos.urls')),
    path('api/bajas/',        include('bajas.urls')),
    path('api/actividades/',  include('actividades.urls')),
    
    # Nueva ruta para el módulo de cursante
    path('api/cursante/',     include('cursante.urls')),
]