from rest_framework import serializers
from .models import Disciplina
 
class DisciplinaSerializer(serializers.ModelSerializer):
    total_pct = serializers.ReadOnlyField()
 
    class Meta:
        model  = Disciplina   # reemplazar con Disciplina al implementar
        fields = '__all__'
 
    def validate(self, data):
        total = (
            float(data.get('teoria_pct', 0)) +
            float(data.get('practica_pct', 0)) +
            float(data.get('otros_pct', 0))
        )
        if abs(total - 100) > 0.01:
            raise serializers.ValidationError(
                f'Los porcentajes deben sumar exactamente 100%. Suma actual: {total}%'
            )
        return data
 