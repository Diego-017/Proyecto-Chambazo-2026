from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('registro/', views.registro_step1, name='registro_step1'),
    path('registro/paso2/', views.registro_step2, name='registro_step2'),
    path('registro/paso3/', views.registro_step3, name='registro_step3'),
    path('trabajo/<int:pk>/', views.trabajo_detalle, name='trabajo_detalle'),
    path('trabajo/<int:pk>/aplicar/', views.aplicar_trabajo, name='aplicar_trabajo'),
    path('trabajos/urgentes/', views.trabajos_urgentes, name='trabajos_urgentes'),
    path('solicitudes/', views.mis_solicitudes, name='mis_solicitudes'),
    path('perfil/', views.perfil_trabajador, name='perfil_trabajador'),
    path('contratista/', views.panel_contratista, name='panel_contratista'),
    path('contratista/publicar/', views.publicar_trabajo, name='publicar_trabajo'),
    path('contratista/trabajo/<int:pk>/editar/', views.editar_trabajo, name='editar_trabajo'),
    path('contratista/trabajo/<int:trabajo_pk>/candidatos/', views.candidatos, name='candidatos'),
    path('contratista/solicitud/<int:solicitud_pk>/contratar/', views.contratar, name='contratar'),
    path('contratista/perfil/', views.perfil_contratista, name='perfil_contratista'),
    path('asistente/', views.asistente, name='asistente'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
