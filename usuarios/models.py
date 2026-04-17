from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    ROL_CHOICES = [
        ('ADMIN', 'Administrador'),
        ('COMANDANTE', 'Comandante'),
        ('JEFE_EVALUACIONES', 'Jefe Evaluaciones'),
        ('INSTRUCTOR', 'Instructor'),
        ('CONSULTA', 'Solo Consulta'),
    ]
    
    rol = models.CharField(
        max_length=30, 
        choices=ROL_CHOICES, 
        default='CONSULTA'
    )
    rango = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.username} — {self.rol}"