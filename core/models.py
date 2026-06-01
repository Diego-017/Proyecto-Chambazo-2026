from django.db import models
from django.contrib.auth.models import User

SKILL_CHOICES = [
    ('electricidad', 'Electricidad'),
    ('plomeria', 'Plomería'),
    ('carpinteria', 'Carpintería'),
    ('pintura', 'Pintura'),
    ('limpieza', 'Limpieza'),
    ('jardineria', 'Jardinería'),
    ('reparaciones', 'Reparaciones'),
    ('instalaciones', 'Instalaciones'),
    ('diseno', 'Diseño'),
    ('acabados', 'Acabados'),
]

CATEGORY_CHOICES = [
    ('electricidad', 'Electricidad'),
    ('plomeria', 'Plomería'),
    ('carpinteria', 'Carpintería'),
    ('pintura', 'Pintura'),
    ('limpieza', 'Limpieza'),
    ('jardineria', 'Jardinería'),
    ('reparaciones', 'Reparaciones'),
    ('instalaciones', 'Instalaciones'),
]

class UserProfile(models.Model):
    ROL_CHOICES = [('trabajador', 'Trabajador'), ('contratista', 'Contratista')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    rol = models.CharField(max_length=20, choices=ROL_CHOICES)
    telefono = models.CharField(max_length=20, blank=True)
    ubicacion = models.CharField(max_length=100, blank=True)
    descripcion = models.TextField(blank=True)
    habilidades = models.JSONField(default=list, blank=True)
    empresa = models.CharField(max_length=100, blank=True)
    verificado = models.BooleanField(default=False)
    calificacion = models.FloatField(default=0.0)
    total_trabajos = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.rol})"

    @property
    def nombre_display(self):
        if self.rol == 'contratista' and self.empresa:
            return self.empresa
        return self.user.get_full_name() or self.user.username

class Trabajo(models.Model):
    contratista = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trabajos_publicados')
    titulo = models.CharField(max_length=200)
    categoria = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=200)
    presupuesto = models.DecimalField(max_digits=10, decimal_places=2)
    es_urgente = models.BooleanField(default=False)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)
    habilidades_req = models.JSONField(default=list, blank=True)

    def __str__(self):
        return self.titulo

    @property
    def tiempo_relativo(self):
        from django.utils import timezone
        diff = timezone.now() - self.creado
        if diff.days > 0:
            return f"Hace {diff.days} día{'s' if diff.days > 1 else ''}"
        hours = diff.seconds // 3600
        if hours > 0:
            return f"Hace {hours} hora{'s' if hours > 1 else ''}"
        mins = diff.seconds // 60
        return f"Hace {mins} minutos"

    @property
    def candidatos_count(self):
        return self.solicitudes.count()

class Solicitud(models.Model):
    STATUS_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('en_revision', 'En revisión'),
        ('aceptado', 'Aceptado'),
        ('rechazado', 'Rechazado'),
        ('contratado', 'Contratado'),
    ]
    trabajo = models.ForeignKey(Trabajo, on_delete=models.CASCADE, related_name='solicitudes')
    trabajador = models.ForeignKey(User, on_delete=models.CASCADE, related_name='solicitudes')
    estado = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendiente')
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('trabajo', 'trabajador')

    def __str__(self):
        return f"{self.trabajador} -> {self.trabajo}"

class Resena(models.Model):
    trabajo = models.ForeignKey(Trabajo, on_delete=models.CASCADE, related_name='resenas', null=True, blank=True)
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resenas_dadas')
    destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resenas_recibidas')
    calificacion = models.IntegerField(default=5)
    comentario = models.TextField()
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reseña de {self.autor} para {self.destinatario}"

class GaleriaItem(models.Model):
    trabajador = models.ForeignKey(User, on_delete=models.CASCADE, related_name='galeria')
    titulo = models.CharField(max_length=100)
    categoria = models.CharField(max_length=50, blank=True)
    imagen = models.ImageField(upload_to='galeria/', null=True, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
