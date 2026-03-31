from rest_framework import serializers
from .models import CategoriaEvaluacion, CriterioEvaluacion, Evaluacion, DetalleEvaluacion

class CriterioSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    class Meta:
        model  = CriterioEvaluacion
        fields = '__all__'

class CategoriaSerializer(serializers.ModelSerializer):
    criterios = CriterioSerializer(many=True, read_only=True)
    class Meta:
        model  = CategoriaEvaluacion
        fields = '__all__'

class DetalleSerializer(serializers.ModelSerializer):
    criterio_nombre   = serializers.CharField(source='criterio.nombre', read_only=True)
    categoria_nombre  = serializers.CharField(source='criterio.categoria.nombre', read_only=True)
    class Meta:
        model  = DetalleEvaluacion
        fields = '__all__'

class EvaluacionSerializer(serializers.ModelSerializer):
    detalles         = DetalleSerializer(many=True, read_only=True)
    personal_nombre  = serializers.CharField(source='personal.__str__', read_only=True)
    evaluador_nombre = serializers.CharField(source='evaluador.get_full_name', read_only=True)
    nivel            = serializers.SerializerMethodField()

    class Meta:
        model  = Evaluacion
        fields = '__all__'

    def get_nivel(self, obj):
        p = obj.puntaje_total
        if p >= 85:   return 'EXCELENTE'
        elif p >= 70: return 'BUENO'
        elif p >= 50: return 'REGULAR'
        return 'CRITICO'

class CrearEvaluacionSerializer(serializers.Serializer):
    personal_id   = serializers.IntegerField()
    periodo       = serializers.CharField()
    observaciones = serializers.CharField(required=False, allow_blank=True)
    puntajes      = serializers.DictField(child=serializers.FloatField())

    def create(self, validated_data):
        from personal.models import PersonalMilitar
        request = self.context['request']
        personal = PersonalMilitar.objects.get(id=validated_data['personal_id'])

        criterios = CriterioEvaluacion.objects.select_related('categoria').all()
        total_peso = 0
        puntaje_ponderado = 0

        evaluacion = Evaluacion.objects.create(
            personal=personal,
            evaluador=request.user,
            periodo=validated_data['periodo'],
            observaciones=validated_data.get('observaciones', ''),
            puntaje_total=0
        )

        for criterio in criterios:
            puntaje = validated_data['puntajes'].get(str(criterio.id), 0)
            DetalleEvaluacion.objects.create(
                evaluacion=evaluacion,
                criterio=criterio,
                puntaje=puntaje
            )
            peso_criterio = criterio.categoria.peso / len(criterio.categoria.criterios.all())
            puntaje_ponderado += puntaje * (peso_criterio / 100)
            total_peso += peso_criterio / 100

        evaluacion.puntaje_total = round(puntaje_ponderado, 2)
        evaluacion.save()
        return evaluacion