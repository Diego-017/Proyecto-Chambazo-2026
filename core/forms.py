from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import UserProfile, Trabajo, Resena, SKILL_CHOICES, CATEGORY_CHOICES

class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'placeholder': 'tu@email.com', 'class': 'form-input'})
    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••', 'class': 'form-input'})
    )

class RegistroStep1Form(forms.Form):
    rol = forms.ChoiceField(choices=[('trabajador', 'Trabajador'), ('contratista', 'Contratista')])

class RegistroStep2TrabajadorForm(forms.Form):
    nombre = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Carlos Rodriguez', 'class': 'form-input'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'carlostrabajador@gmail.com', 'class': 'form-input'}))
    telefono = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'placeholder': '6789-9087', 'class': 'form-input'}))
    ubicacion = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'San Miguel', 'class': 'form-input'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': '••••••••', 'class': 'form-input'}))
    password2 = forms.CharField(label='Confirmar contraseña', widget=forms.PasswordInput(attrs={'placeholder': '••••••••', 'class': 'form-input'}))

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('password2'):
            raise forms.ValidationError('Las contraseñas no coinciden.')
        return cleaned

class RegistroStep2ContratistaForm(forms.Form):
    empresa = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Mi Empresa S.A.', 'class': 'form-input'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'correo@ejemplo.com', 'class': 'form-input'}))
    telefono = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'placeholder': '+503 7123-4567', 'class': 'form-input'}))
    ubicacion = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'San Salvador, El Salvador', 'class': 'form-input'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': '••••••••', 'class': 'form-input'}))
    password2 = forms.CharField(label='Confirmar contraseña', widget=forms.PasswordInput(attrs={'placeholder': '••••••••', 'class': 'form-input'}))

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('password2'):
            raise forms.ValidationError('Las contraseñas no coinciden.')
        return cleaned

class RegistroStep3TrabajadorForm(forms.Form):
    habilidades = forms.MultipleChoiceField(
        choices=SKILL_CHOICES,
        widget=forms.CheckboxSelectMultiple(),
        required=False
    )
    terminos = forms.BooleanField(required=True, label='Acepto los Términos y Condiciones')

class RegistroStep3ContratistaForm(forms.Form):
    descripcion = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Cuéntanos sobre tu empresa, qué tipo de trabajos sueles necesitar, etc.',
            'class': 'form-input', 'rows': 5
        }),
        required=False
    )
    terminos = forms.BooleanField(required=True, label='Acepto los Términos y Condiciones')

class TrabajoForm(forms.ModelForm):
    es_urgente = forms.BooleanField(required=False, label='¿Es urgente? Tu publicación aparecerá destacada')

    class Meta:
        model = Trabajo
        fields = ['titulo', 'categoria', 'descripcion', 'ubicacion', 'presupuesto', 'es_urgente']
        widgets = {
            'titulo': forms.TextInput(attrs={'placeholder': 'Ej: Instalación eléctrica en departamento', 'class': 'form-input'}),
            'categoria': forms.Select(attrs={'class': 'form-input'}),
            'descripcion': forms.Textarea(attrs={'placeholder': 'Describe lo que necesitas hacer, horarios, materiales necesarios, etc.', 'class': 'form-input', 'rows': 4}),
            'ubicacion': forms.TextInput(attrs={'placeholder': 'Ej: Boulevard de Los Héroes, San Salvador', 'class': 'form-input'}),
            'presupuesto': forms.NumberInput(attrs={'placeholder': '80', 'class': 'form-input'}),
        }

class ResenaForm(forms.ModelForm):
    class Meta:
        model = Resena
        fields = ['calificacion', 'comentario']
        widgets = {
            'calificacion': forms.NumberInput(attrs={'min': 1, 'max': 5, 'class': 'form-input'}),
            'comentario': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
