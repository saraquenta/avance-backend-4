from django.db import models
from django.utils import timezone
 
 
class Disciplina(models.Model):
    TIPO_CHOICES = [
        ('Arte Marcial', 'Arte Marcial'),
        ('Defensa Personal', 'Defensa Personal'),
        ('Deporte de Combate', 'Deporte de Combate'),
    ]
 
    nombre       = models.CharField(max_length=100)
    codigo       = models.CharField(max_length=20, unique=True)
    tipo         = models.CharField(max_length=30, choices=TIPO_CHOICES, default='Arte Marcial')
    teoria_pct   = models.DecimalField(max_digits=5, decimal_places=2, default=30,
                                        verbose_name='Teoría (%)')
    practica_pct = models.DecimalField(max_digits=5, decimal_places=2, default=60,
                                        verbose_name='Práctica (%)')
    otros_pct    = models.DecimalField(max_digits=5, decimal_places=2, default=10,
                                        verbose_name='Otros (%)')
    activo       = models.BooleanField(default=True)
    creado_en    = models.DateTimeField(auto_now_add=True)
 
    class Meta:
        ordering = ['nombre']
        verbose_name = 'Disciplina'
        verbose_name_plural = 'Disciplinas'
 
    def __str__(self):
        return f"{self.nombre} ({self.tipo})"
 
    @property
    def total_pct(self):
        return self.teoria_pct + self.practica_pct + self.otros_pct
 