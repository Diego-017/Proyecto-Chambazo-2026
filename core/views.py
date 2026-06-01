from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Avg
from django.utils import timezone
from .models import UserProfile, Trabajo, Solicitud, Resena, GaleriaItem, SKILL_CHOICES
from .forms import (LoginForm, RegistroStep1Form, RegistroStep2TrabajadorForm,
                    RegistroStep2ContratistaForm, RegistroStep3TrabajadorForm,
                    RegistroStep3ContratistaForm, TrabajoForm, ResenaForm)

# ---------- AUTH ----------

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    error = None
    rol_seleccionado = None
    
    if request.method == 'POST':
        email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        rol = request.POST.get('rol_login')
        
        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
            if user:
                # Verify role matches
                if hasattr(user, 'profile') and user.profile.rol == rol:
                    login(request, user)
                    return redirect('home')
                else:
                    error = 'El rol seleccionado no corresponde a tu cuenta.'
            else:
                error = 'Correo o contraseña incorrectos.'
        except User.DoesNotExist:
            error = 'No existe una cuenta con ese correo.'
    
    return render(request, 'core/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


def registro_step1(request):
    if request.method == 'POST':
        rol = request.POST.get('rol')
        if rol in ['trabajador', 'contratista']:
            request.session['reg_rol'] = rol
            return redirect('registro_step2')
    return render(request, 'core/registro_step1.html')


def registro_step2(request):
    rol = request.session.get('reg_rol')
    if not rol:
        return redirect('registro_step1')
    
    FormClass = RegistroStep2TrabajadorForm if rol == 'trabajador' else RegistroStep2ContratistaForm
    
    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            if User.objects.filter(email=data['email']).exists():
                form.add_error('email', 'Ya existe una cuenta con ese correo.')
            else:
                request.session['reg_data'] = data
                return redirect('registro_step3')
    else:
        form = FormClass()
    
    return render(request, 'core/registro_step2.html', {'form': form, 'rol': rol})


def registro_step3(request):
    rol = request.session.get('reg_rol')
    reg_data = request.session.get('reg_data')
    if not rol or not reg_data:
        return redirect('registro_step1')
    
    FormClass = RegistroStep3TrabajadorForm if rol == 'trabajador' else RegistroStep3ContratistaForm
    
    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            data = reg_data
            nombre_parts = data.get('nombre', '').split(' ', 1) if rol == 'trabajador' else ['', '']
            first_name = nombre_parts[0]
            last_name = nombre_parts[1] if len(nombre_parts) > 1 else ''
            
            username = data['email'].split('@')[0]
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            
            user = User.objects.create_user(
                username=username,
                email=data['email'],
                password=data['password'],
                first_name=first_name,
                last_name=last_name
            )
            
            profile_kwargs = {
                'user': user,
                'rol': rol,
                'telefono': data.get('telefono', ''),
                'ubicacion': data.get('ubicacion', ''),
            }
            
            if rol == 'trabajador':
                habilidades = form.cleaned_data.get('habilidades', [])
                profile_kwargs['habilidades'] = list(habilidades)
            else:
                profile_kwargs['empresa'] = data.get('empresa', '')
                profile_kwargs['descripcion'] = form.cleaned_data.get('descripcion', '')
            
            UserProfile.objects.create(**profile_kwargs)
            
            # Clear session
            del request.session['reg_rol']
            del request.session['reg_data']
            
            login(request, user)
            return redirect('home')
    else:
        form = FormClass()
    
    return render(request, 'core/registro_step3.html', {'form': form, 'rol': rol, 'skills': SKILL_CHOICES})


# ---------- HOME ----------

@login_required
def home(request):
    profile = request.user.profile
    
    if profile.rol == 'contratista':
        return redirect('panel_contratista')
    
    # Trabajador home
    q = request.GET.get('q', '')
    categoria = request.GET.get('categoria', '')
    
    trabajos = Trabajo.objects.filter(activo=True).order_by('-creado')
    if q:
        trabajos = trabajos.filter(Q(titulo__icontains=q) | Q(descripcion__icontains=q))
    if categoria:
        trabajos = trabajos.filter(categoria=categoria)
    
    stats = {
        'trabajos_hoy': Trabajo.objects.filter(
            activo=True,
            creado__date=timezone.now().date()
        ).count(),
        'total_trabajadores': UserProfile.objects.filter(rol='trabajador').count(),
        'calificacion_promedio': Resena.objects.aggregate(avg=Avg('calificacion'))['avg'] or 4.8,
    }
    
    notificaciones = Solicitud.objects.filter(
        trabajador=request.user,
        estado='aceptado'
    ).count()
    
    return render(request, 'core/home_trabajador.html', {
        'trabajos': trabajos,
        'stats': stats,
        'q': q,
        'categoria_sel': categoria,
        'skills': SKILL_CHOICES,
        'notificaciones': notificaciones,
    })


# ---------- TRABAJOS ----------

@login_required
def trabajo_detalle(request, pk):
    trabajo = get_object_or_404(Trabajo, pk=pk, activo=True)
    ya_aplico = False
    if request.user.profile.rol == 'trabajador':
        ya_aplico = Solicitud.objects.filter(trabajo=trabajo, trabajador=request.user).exists()
    
    return render(request, 'core/trabajo_detalle.html', {
        'trabajo': trabajo,
        'ya_aplico': ya_aplico,
    })


@login_required
def aplicar_trabajo(request, pk):
    if request.user.profile.rol != 'trabajador':
        return redirect('home')
    
    trabajo = get_object_or_404(Trabajo, pk=pk, activo=True)
    solicitud, created = Solicitud.objects.get_or_create(
        trabajo=trabajo,
        trabajador=request.user
    )
    
    if created:
        return render(request, 'core/solicitud_enviada.html', {'trabajo': trabajo, 'solicitud': solicitud})
    
    messages.info(request, 'Ya aplicaste a este trabajo.')
    return redirect('trabajo_detalle', pk=pk)


@login_required
def trabajos_urgentes(request):
    trabajos = Trabajo.objects.filter(activo=True, es_urgente=True).order_by('-creado')
    return render(request, 'core/trabajos_urgentes.html', {'trabajos': trabajos})


# ---------- SOLICITUDES ----------

@login_required
def mis_solicitudes(request):
    if request.user.profile.rol != 'trabajador':
        return redirect('home')
    solicitudes = Solicitud.objects.filter(trabajador=request.user).order_by('-creado')
    return render(request, 'core/mis_solicitudes.html', {'solicitudes': solicitudes})


# ---------- PERFIL TRABAJADOR ----------

@login_required
def perfil_trabajador(request):
    profile = request.user.profile
    resenas = Resena.objects.filter(destinatario=request.user).order_by('-creado')
    galeria = GaleriaItem.objects.filter(trabajador=request.user)
    
    avg_cal = resenas.aggregate(avg=Avg('calificacion'))['avg']
    if avg_cal:
        profile.calificacion = round(avg_cal, 1)
        profile.total_trabajos = Solicitud.objects.filter(
            trabajador=request.user, estado='contratado'
        ).count()
        profile.save()
    
    return render(request, 'core/perfil_trabajador.html', {
        'profile': profile,
        'resenas': resenas,
        'galeria': galeria,
    })


# ---------- PANEL CONTRATISTA ----------

@login_required
def panel_contratista(request):
    if request.user.profile.rol != 'contratista':
        return redirect('home')
    
    trabajos = Trabajo.objects.filter(contratista=request.user).order_by('-creado')
    stats = {
        'activas': trabajos.filter(activo=True).count(),
        'candidatos': Solicitud.objects.filter(trabajo__contratista=request.user).count(),
        'reputacion': Resena.objects.filter(destinatario=request.user).aggregate(avg=Avg('calificacion'))['avg'] or 4.9,
    }
    notificaciones = Solicitud.objects.filter(
        trabajo__contratista=request.user,
        estado='pendiente'
    ).count()
    
    return render(request, 'core/panel_contratista.html', {
        'trabajos': trabajos,
        'stats': stats,
        'notificaciones': notificaciones,
    })


@login_required
def publicar_trabajo(request):
    if request.user.profile.rol != 'contratista':
        return redirect('home')
    
    if request.method == 'POST':
        form = TrabajoForm(request.POST)
        if form.is_valid():
            trabajo = form.save(commit=False)
            trabajo.contratista = request.user
            trabajo.save()
            messages.success(request, '¡Trabajo publicado exitosamente!')
            return redirect('panel_contratista')
    else:
        form = TrabajoForm()
    
    return render(request, 'core/publicar_trabajo.html', {'form': form})


@login_required
def editar_trabajo(request, pk):
    trabajo = get_object_or_404(Trabajo, pk=pk, contratista=request.user)
    if request.method == 'POST':
        form = TrabajoForm(request.POST, instance=trabajo)
        if form.is_valid():
            form.save()
            return redirect('panel_contratista')
    else:
        form = TrabajoForm(instance=trabajo)
    return render(request, 'core/publicar_trabajo.html', {'form': form, 'editar': True})


@login_required
def candidatos(request, trabajo_pk):
    trabajo = get_object_or_404(Trabajo, pk=trabajo_pk, contratista=request.user)
    solicitudes = Solicitud.objects.filter(trabajo=trabajo).select_related('trabajador__profile')
    return render(request, 'core/candidatos.html', {'trabajo': trabajo, 'solicitudes': solicitudes})


@login_required
def contratar(request, solicitud_pk):
    solicitud = get_object_or_404(Solicitud, pk=solicitud_pk, trabajo__contratista=request.user)
    solicitud.estado = 'contratado'
    solicitud.save()
    return redirect('candidatos', trabajo_pk=solicitud.trabajo.pk)


@login_required
def perfil_contratista(request):
    profile = request.user.profile
    trabajos_count = Trabajo.objects.filter(contratista=request.user).count()
    completados = Solicitud.objects.filter(trabajo__contratista=request.user, estado='contratado').count()
    return render(request, 'core/perfil_contratista.html', {
        'profile': profile,
        'trabajos_count': trabajos_count,
        'completados': completados,
    })


# ---------- ASISTENTE ----------

@login_required
def asistente(request):
    return render(request, 'core/asistente.html')
