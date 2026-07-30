from django.contrib import admin
from django import forms
from django.utils.html import format_html
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.admin import AdminSite
from django.urls import reverse
from django.http import HttpResponseRedirect


# Reemplazo del admin de Django por uno personalizado
class AdminModificado(AdminSite):
    # Distintos titulos del index
    site_header = "Administrador de usuarios"
    site_title = "Admin - Institución Ejemplo"
    index_title = "¡Bienvenido!"
    
    # Pasa los estilos para utilizarlos en la plantilla nueva, que hereda de la 
    # plantilla base del admin
    def each_context(self, request):
        context = super().each_context(request)
        context.pop('site_url', None)
        context['extra_css'] = ['app_gestion/css/estilos-personalizados-panel-django.css']
        return context

# Modifición del formulario de creación de usuarios
class FormularioCreacionUsuarioModificado(UserCreationForm):
    # Se agregan nuevos campos y su formato. Algunos si bien se incluye en User, 
    # por defecto no se muestra
    email = forms.EmailField(required=True)
    # Define el modelo a utilizar y los campos a usar del mismo
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Ya existe un usuario con este correo electrónico.")
        return email
    
    # Función que define que el usuario creado es staff por defecto
    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = True
        user.is_superuser = True
        if commit:
            user.save()
        return user
    
# Modificación de la sección usuarios en el admin personalizado
class AdministradorUsuarioModificado(BaseUserAdmin):
    # Se indica el fromulario a utilizar para la carga que es el modificado antes 
    add_form=FormularioCreacionUsuarioModificado
    # Se indican los campos a mostrar en la tabla
    list_display = ('username', 'email')
    # Campos según cuales buscar
    search_fields = ()
    # Campos según cuales filtrar
    list_filter=()
    # acciones posibles en vista de tabla
    actions = None
    # Campos según cuales se pueden ordenar los datos
    ordering = ('username',)
    # Campos de solo lectura
    readonly_fields= ('last_login',)
    # Secciones y organización de los campos en el formulario de edición
    fieldsets = (
        ('Información de incio', {'fields': ('username', 'password')}),
        ('Información personal', {'fields': ('email',)}),
        ('Fechas importantes', {'fields': ('last_login',)}),
    )
    # Secciones y organización de los campos en el formulario de creación
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )

    # Cambios en el formulario de edición
    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        # Indica que no se muestre el botón de guardar y continuar
        extra_context['show_save_and_continue'] = False
        # Indica que no se muestre el botón de guardar y agregar otro
        extra_context['show_save_and_add_another'] = False
        return super().change_view(request, object_id, form_url, extra_context=extra_context)
    
    # Cambios en el formulario de creación
    def add_view(self, request, form_url='', extra_context=None):
        extra_context = extra_context or {}
        # Indica que no se muestre el botón de guardar y continuar
        extra_context['show_save_and_continue'] = False
        # Indica que no se muestre el botón de guardar y agregar otro
        extra_context['show_save_and_add_another'] = False
        return super().add_view(request, form_url, extra_context=extra_context)
    
    # Indica que se debe redirigir directamente a la página con la tabla al crear un nuevo usuario
    def response_add(self, request, obj, post_url_continue=None):
        return HttpResponseRedirect(reverse('admin:auth_user_changelist'))
    
    # Modifica la lista de usuarios que se muestran en el admin, excluyendo al que tiene el username indicado
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.exclude(username="SuperUsuarioApp")

    # Impide que cualquier usuario pueda editar al usuario indicado
    def has_change_permission(self, request, obj=None):
        if obj and obj.username == "SuperUsuarioApp":
            return False
        return super().has_change_permission(request, obj)

    # Evita que se pueda eliminar al usuario indicado
    def has_delete_permission(self, request, obj=None):
        if obj and obj.username == "SuperUsuarioApp":
            return False
        return super().has_delete_permission(request, obj)

# Definición del nombre para referirse al panel de administración personalizado
sitio_administracion_personalizado = AdminModificado(name='sitio_administracion_personalizado')

# Agrega la clase usuario y la sección usuarios modificada en el admin personalizado
sitio_administracion_personalizado.register(User, AdministradorUsuarioModificado)
