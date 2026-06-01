from django.contrib import admin
from .models import UserProfile, Trabajo, Solicitud, Resena, GaleriaItem

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'rol', 'ubicacion', 'calificacion', 'verificado']
    list_filter = ['rol', 'verificado']

@admin.register(Trabajo)
class TrabajoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'contratista', 'categoria', 'presupuesto', 'es_urgente', 'activo', 'creado']
    list_filter = ['categoria', 'es_urgente', 'activo']

@admin.register(Solicitud)
class SolicitudAdmin(admin.ModelAdmin):
    list_display = ['trabajador', 'trabajo', 'estado', 'creado']
    list_filter = ['estado']

@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ['autor', 'destinatario', 'calificacion', 'creado']

admin.site.register(GaleriaItem)
