# 🟢 Chambazo - Plataforma de empleo local

**"Encuentra trabajo rápido y cerca de ti"**

## 📋 Páginas implementadas (basadas en el prototipo)

| Página | URL | Descripción |
|--------|-----|-------------|
| Login | `/login/` | Inicio de sesión como Trabajador o Contratista |
| Registro paso 1 | `/registro/` | Selección de rol |
| Registro paso 2 | `/registro/paso2/` | Información básica |
| Registro paso 3 | `/registro/paso3/` | Habilidades / descripción empresa |
| Home Trabajador | `/` | Oportunidades cercanas + búsqueda |
| Detalle trabajo | `/trabajo/<id>/` | Detalle completo + aplicar |
| Trabajos urgentes | `/trabajos/urgentes/` | Lista urgentes |
| Mis solicitudes | `/solicitudes/` | Seguimiento en tiempo real |
| Perfil trabajador | `/perfil/` | Galería, reseñas, cerrar sesión |
| Asistente | `/asistente/` | Chat de ayuda |
| Panel contratista | `/contratista/` | Dashboard con publicaciones |
| Publicar trabajo | `/contratista/publicar/` | Formulario + mapa |
| Candidatos | `/contratista/trabajo/<id>/candidatos/` | Ver y contratar candidatos |
| Perfil contratista | `/contratista/perfil/` | Info y estadísticas |
| Admin | `/admin/` | Panel de administración |

## 🚀 Instalación y ejecución

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Aplicar migraciones
python manage.py migrate

# 3. Crear datos de demo (opcional, ya incluidos)
# python manage.py shell < seed.py

# 4. Correr el servidor
python manage.py runserver
```

Luego abre: http://127.0.0.1:8000

## 👤 Usuarios demo

| Usuario | Email | Contraseña | Rol |
|---------|-------|------------|-----|
| Carlos Rodríguez | carlos@gmail.com | demo1234 | Trabajador |
| Constructora ABC | empresa@constructora.com | demo1234 | Contratista |
| Juan Pérez | juan@email.com | demo1234 | Contratista |
| Admin | admin@chambazo.com | admin123 | Superusuario |

## 🎨 Diseño

- Colores: Verde `#2EAD5F` (trabajador) / Amarillo `#F5A623` (contratista)
- Sin librerías externas (CSS puro, 100% fiel al prototipo)
- Responsive y mobile-first

## 📁 Estructura

```
chambazo/
├── core/
│   ├── models.py       # UserProfile, Trabajo, Solicitud, Resena, Galeria
│   ├── views.py        # Todas las vistas
│   ├── forms.py        # Formularios registro, login, trabajo
│   ├── admin.py        # Panel de administración
│   └── templates/core/ # 14 templates HTML
├── static/css/
│   └── chambazo.css    # Estilos completos (~800 líneas)
├── chambazo/
│   ├── settings.py
│   └── urls.py
└── manage.py
```
