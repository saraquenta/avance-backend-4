import requests as http_requests
from datetime import date
from django.db.models import Avg, Count, Q
from django.http import FileResponse
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import CategoriaEvaluacion, Evaluacion, CriterioEvaluacion, DetalleEvaluacion
from .serializers import CategoriaSerializer, EvaluacionSerializer, CrearEvaluacionSerializer
from .reportes import reporte_individual, reporte_general

# --- Vistas de Configuración y Listado ---

class CategoriasView(generics.ListAPIView):
    queryset = CategoriaEvaluacion.objects.prefetch_related('criterios').all()
    serializer_class = CategoriaSerializer
    permission_classes = [IsAuthenticated]

class EvaluacionListView(generics.ListAPIView):
    serializer_class = EvaluacionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Evaluacion.objects.select_related(
            'personal', 'evaluador'
        ).prefetch_related('detalles__criterio__categoria')
        
        personal_id = self.request.query_params.get('personal_id')
        if personal_id:
            qs = qs.filter(personal_id=personal_id)
        return qs

# --- Vistas de Operaciones (CRUD) ---

class CrearEvaluacionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CrearEvaluacionSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            evaluacion = serializer.save()
            return Response(EvaluacionSerializer(evaluacion).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class EvaluacionDetailView(generics.RetrieveDestroyAPIView):
    queryset = Evaluacion.objects.all()
    serializer_class = EvaluacionSerializer
    permission_classes = [IsAuthenticated]

# --- Dashboard y Estadísticas ---

class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from personal.models import PersonalMilitar
        
        personal_activo = PersonalMilitar.objects.filter(estado='ACTIVO').count()
        mes_actual = date.today().month
        evaluaciones_mes = Evaluacion.objects.filter(fecha__month=mes_actual).count()
        
        promedio = Evaluacion.objects.aggregate(avg=Avg('puntaje_total'))['avg']
        promedio_general = round(promedio, 1) if promedio else 0

        niveles = Evaluacion.objects.aggregate(
            EXCELENTE=Count('id', filter=Q(puntaje_total__gte=85)),
            BUENO=Count('id', filter=Q(puntaje_total__gte=70, puntaje_total__lt=85)),
            REGULAR=Count('id', filter=Q(puntaje_total__gte=50, puntaje_total__lt=70)),
            CRITICO=Count('id', filter=Q(puntaje_total__lt=50))
        )

        alertas = niveles['CRITICO']

        recientes = Evaluacion.objects.select_related('personal').order_by('-fecha')[:5]
        recientes_data = [
            {
                'personal': str(ev.personal),
                'puntaje':  ev.puntaje_total,
                'fecha':    str(ev.fecha),
                'periodo':  ev.periodo,
            }
            for ev in recientes
        ]

        return Response({
            'personal_activo':  personal_activo,
            'evaluaciones_mes': evaluaciones_mes,
            'promedio_general': promedio_general,
            'alertas':          alertas,
            'niveles':          niveles,
            'recientes':        recientes_data,
        })

# --- Generación de Reportes PDF ---

class ReporteIndividualView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        from personal.models import PersonalMilitar
        try:
            personal = PersonalMilitar.objects.get(id=pk)
            evaluaciones = Evaluacion.objects.filter(
                personal=personal
            ).prefetch_related('detalles__criterio__categoria').order_by('-fecha')
            
            buffer = reporte_individual(personal, evaluaciones)
            
            return FileResponse(
                buffer, 
                as_attachment=True,
                filename=f'reporte_{personal.apellido}_{personal.nombre}.pdf',
                content_type='application/pdf'
            )
        except PersonalMilitar.DoesNotExist:
            return Response({'error': 'Personal no encontrado'}, status=status.HTTP_404_NOT_FOUND)

class ReporteGeneralView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from personal.models import PersonalMilitar
        
        personal_list = list(PersonalMilitar.objects.filter(estado='ACTIVO'))
        evaluaciones_list = list(Evaluacion.objects.select_related('personal').all())
        
        buffer = reporte_general(personal_list, evaluaciones_list)
        
        return FileResponse(
            buffer, 
            as_attachment=True,
            filename='reporte_general_unidad.pdf',
            content_type='application/pdf'
        )

# --- Integración de API Externa ---

class ClimaBoliviaView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        url = (
            "https://api.open-meteo.com/v1/forecast"
            "?latitude=-16.5&longitude=-68.15"
            "&current=temperature_2m,windspeed_10m,weathercode"
            "&daily=temperature_2m_max,temperature_2m_min"
            "&timezone=America%2FLa_Paz"
            "&forecast_days=3"
        )

        try:
            respuesta = http_requests.get(url, timeout=10)
            respuesta.raise_for_status()
            datos = respuesta.json()

            actual = datos.get("current", {})
            diario = datos.get("daily", {})

            return Response({
                "fuente": "Open-Meteo API",
                "ciudad": "La Paz, Bolivia",
                "actual": {
                    "temperatura_c": actual.get("temperature_2m"),
                    "viento_kmh":    actual.get("windspeed_10m"),
                    "codigo_clima":  actual.get("weathercode"),
                    "hora_medicion": actual.get("time"),
                },
                "pronostico_3_dias": [
                    {
                        "fecha":    diario["time"][i],
                        "temp_max": diario["temperature_2m_max"][i],
                        "temp_min": diario["temperature_2m_min"][i],
                    }
                    for i in range(len(diario.get("time", [])))
                ],
                "estado": "API externa consumida correctamente",
            })

        except http_requests.exceptions.RequestException:
            return Response({"error": "Error de conexión con el servicio de clima"}, status=503)
        except Exception as e:
            return Response({"error": str(e)}, status=500)

# --- Competencias por Personal ---

class CompetenciasPersonalView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        from personal.models import PersonalMilitar
        
        try:
            personal = PersonalMilitar.objects.get(id=pk)
        except PersonalMilitar.DoesNotExist:
            return Response({'error': 'Personal no encontrado'}, status=404)

        criterios = CriterioEvaluacion.objects.select_related('categoria').all()
        competencias = []

        for criterio in criterios:
            promedio = DetalleEvaluacion.objects.filter(
                evaluacion__personal=personal,
                criterio=criterio
            ).aggregate(avg=Avg('puntaje'))['avg']
            
            competencias.append({
                'nombre':    criterio.nombre,
                'categoria': criterio.categoria.nombre,
                'puntaje':   round(promedio, 1) if promedio else 0,
            })

        ultima = Evaluacion.objects.filter(
            personal=personal
        ).order_by('-fecha').first()

        return Response({
            'personal':           str(personal),
            'total_evaluaciones': Evaluacion.objects.filter(personal=personal).count(),
            'ultima_evaluacion':  str(ultima.fecha) if ultima else None,
            'puntaje_total':      ultima.puntaje_total if ultima else 0,
            'competencias':       competencias,
        })

# ================================================================
# VISTAS NUEVAS — SPRINT 4
# ================================================================

class HistorialProgresoView(APIView):
    """
    GET /api/evaluaciones/historial/{id}/
    Retorna el historial cronológico de evaluaciones para el Canvas API.
    Parámetros opcionales: ?meta=80  ?limite=10
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        from personal.models import PersonalMilitar
        try:
            personal = PersonalMilitar.objects.get(id=pk)
        except PersonalMilitar.DoesNotExist:
            return Response({'error': 'Personal no encontrado'}, status=404)

        limite = int(request.query_params.get('limite', 20))
        evaluaciones = Evaluacion.objects.filter(personal=personal).order_by('fecha')[:limite]

        historial = []
        for ev in evaluaciones:
            nivel = 'EXCELENTE' if ev.puntaje_total >= 85 else \
                    'BUENO'      if ev.puntaje_total >= 70 else \
                    'REGULAR'    if ev.puntaje_total >= 50 else 'CRITICO'
            historial.append({
                'id':      ev.id,
                'fecha':   str(ev.fecha),
                'periodo': ev.periodo,
                'puntaje': ev.puntaje_total,
                'nivel':   nivel,
            })

        meta = float(request.query_params.get('meta', 75.0))
        return Response({
            'personal_id':     pk,
            'personal_nombre': str(personal),
            'historial':       historial,
            'meta':            meta,
        })


class TecnicasMultimediaView(APIView):
    """
    GET /api/evaluaciones/tecnicas-multimedia/{id}/
    Retorna las técnicas ordenadas por puntaje más débil (prioridad de aprendizaje).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        from personal.models import PersonalMilitar
        try:
            personal = PersonalMilitar.objects.get(id=pk)
        except PersonalMilitar.DoesNotExist:
            return Response({'error': 'Personal no encontrado'}, status=404)

        criterios = CriterioEvaluacion.objects.select_related('categoria').all()
        tecnicas = []

        for criterio in criterios:
            promedio = DetalleEvaluacion.objects.filter(
                evaluacion__personal=personal,
                criterio=criterio
            ).aggregate(avg=Avg('puntaje'))['avg']

            puntaje = round(promedio, 1) if promedio else 0

            tecnicas.append({
                'criterio_id': criterio.id,
                'nombre':      criterio.nombre,
                'categoria':   criterio.categoria.nombre,
                'puntaje':     puntaje,
                'video_file':  'tecnica_general.mp4',
                'prioridad':   puntaje < 60,
            })

        tecnicas.sort(key=lambda x: x['puntaje'])
        return Response({'tecnicas': tecnicas})


# Variable en memoria para la meta global (persiste mientras corre el servidor)
_META_GLOBAL = {'valor': 75.0}

class MetaDashboardView(APIView):
    """
    GET  /api/evaluaciones/meta/        → Lee la meta configurable
    POST /api/evaluaciones/meta/        → Guarda nueva meta (solo ADMIN)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({'meta': _META_GLOBAL['valor']})

    def post(self, request):
        if not request.user.is_staff:
            return Response({'error': 'Solo admin'}, status=403)
        _META_GLOBAL['valor'] = float(request.data.get('meta', 75.0))
        return Response({'mensaje': 'Meta actualizada', 'meta': _META_GLOBAL['valor']})


class VistaVistoMultimediaView(APIView):
    """
    POST /api/evaluaciones/multimedia/visto/
    Registra que un video/técnica fue marcado como visto por el usuario.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Aquí puedes extender la lógica para persistir en BD si lo necesitas
        return Response({'status': 'visto'})