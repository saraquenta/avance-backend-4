from rest_framework import serializers
from .models import Actividad, ParticipacionActividad

class ActividadSerializer(serializers.ModelSerializer):
    disciplina_nombre = serializers.SerializerMethodField()
    instructor_nombre = serializers.SerializerMethodField()
    participaciones_count = serializers.SerializerMethodField()

    class Meta:
        model  = Actividad  # Reemplazado None con el modelo Actividad
        fields = '__all__'

    def get_disciplina_nombre(self, obj):
        return obj.disciplina.nombre if obj.disciplina else None

    def get_instructor_nombre(self, obj):
        return obj.instructor_responsable.get_full_name() if obj.instructor_responsable else None

    def get_participaciones_count(self, obj):
        # Cuenta cuántos militares están inscritos en esta actividad
        return obj.participaciones.count()


class ParticipacionSerializer(serializers.ModelSerializer):
    cursante_nombre = serializers.SerializerMethodField()

    class Meta:
        model  = ParticipacionActividad  # Reemplazado None con ParticipacionActividad
        fields = '__all__'

    def get_cursante_nombre(self, obj):
        # Retorna el nombre legible para el frontend
        return f"{obj.cursante.apellido} {obj.cursante.nombre}"