from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms
from django.forms import ModelForm
from django.forms.models import inlineformset_factory
from django.core.files.uploadedfile import InMemoryUploadedFile
from PIL import Image
from io import BytesIO
from PIL import features

from .models import Noticia, CategoriaNoticia, Evento, CategoriaEvento, Taller, Area, ImagenExtra


####################################################### Formularios para la sección Nuestro Trabajo #######################################################

# Formulario para Categorias de noticias
class FormularioArea(ModelForm):
    class Meta:
        #indicar el modelo del cual se quiere crear un formulario
        model=Area
        # indicar los campos que debe tener el formulario
        fields=['nombre','descripcion','imagen']

    def __init__(self, *args, **kwargs):
        super().__init__(*args,**kwargs)
        self.fields['nombre'].label='Nombre del área*'
        self.fields['nombre'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba el nombre del área'})
        self.fields['descripcion'].label='Descripción del área*'
        self.fields['descripcion'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba una breve descripción del área'})
        self.fields['imagen'].label='Imagen*'
        self.fields['imagen'].widget.attrs.update({'class': 'form-control'})

    def clean_imagen(self):
        imagen = self.files.get('imagen')
        if imagen:
            ext_permitidas = ['.jpg', '.jpeg', '.png', '.webp']
            if not any(imagen.name.lower().endswith(ext) for ext in ext_permitidas):
                raise forms.ValidationError("Solo se permiten imágenes en formato JPG, PNG o WebP.")
            
            img = Image.open(imagen)

            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")

            if img.width > 1200:
                img.thumbnail((1200, 1200))

            print(features.check("webp"))
            buffer = BytesIO()
            img.save(buffer, format='WEBP', quality=75, method=6)

            buffer.seek(0)

            # Crear archivo Django válido
            imagen_optimizada = InMemoryUploadedFile(
                buffer,              # archivo en memoria
                'ImageField',        # nombre del campo (puede ser cualquiera)
                'temp.webp',        # nombre del archivo
                'image/webp',        # tipo MIME
                buffer.getbuffer().nbytes,  # tamaño
                None
            )
            return imagen_optimizada
        return self.instance.imagen   

# Formulario para Talleres
class FormularioTaller(ModelForm):
    class Meta:
        #indicar el modelo del cual se quiere crear un formulario
        model=Taller
        # indicar los campos que debe tener el formulario
        fields=['titulo','descripcion','formulario','imagen']

    def __init__(self, *args, **kwargs):
        super().__init__(*args,**kwargs)
        self.fields['titulo'].label='Título del taller*'
        self.fields['titulo'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba el título del taller'})
        self.fields['descripcion'].label='Descripción del taller*'
        self.fields['descripcion'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba una breve descripción del taller'})
        self.fields['formulario'].label='Fromulario de inscripción'
        self.fields['formulario'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba el título del taller'})
        self.fields['imagen'].label='Imagen*'
        self.fields['imagen'].widget.attrs.update({'class': 'form-control'})

    def clean_imagen(self):
        imagen = self.files.get('imagen')
        if imagen:
            ext_permitidas = ['.jpg', '.jpeg', '.png', '.webp']
            if not any(imagen.name.lower().endswith(ext) for ext in ext_permitidas):
                raise forms.ValidationError("Solo se permiten imágenes en formato JPG, PNG o WebP.")
            
            img = Image.open(imagen)

            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")

            if img.width > 1200:
                img.thumbnail((1200, 1200))

            print(features.check("webp"))
            buffer = BytesIO()
            img.save(buffer, format='WEBP', quality=75, method=6)

            buffer.seek(0)

            # Crear archivo Django válido
            imagen_optimizada = InMemoryUploadedFile(
                buffer,              # archivo en memoria
                'ImageField',        # nombre del campo (puede ser cualquiera)
                'temp.webp',        # nombre del archivo
                'image/webp',        # tipo MIME
                buffer.getbuffer().nbytes,  # tamaño
                None
            )
            return imagen_optimizada
        return self.instance.imagen 

# Formulario para Imágenes extra del taller
class FormularioImagenExtra(ModelForm):
    class Meta:
        #indicar el modelo del cual se quiere crear un formulario
        model=ImagenExtra
        # indicar los campos que debe tener el formulario
        fields=['titulo','direccion','taller']

    def __init__(self, *args, **kwargs):
        super().__init__(*args,**kwargs)
        self.fields['titulo'].label='Título de la imagen*'
        self.fields['titulo'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba el título de la imagen'})
        self.fields['direccion'].label='Imagen*'
        self.fields['direccion'].widget.attrs.update({'class': 'form-control',})
        self.fields['taller'].label='Nombre del taller'
        self.fields['taller'].widget.attrs.update({'class': 'form-control',})

    def clean_imagen(self):
        imagen = self.files.get('imagen')
        if imagen:
            ext_permitidas = ['.jpg', '.jpeg', '.png', '.webp']
            if not any(imagen.name.lower().endswith(ext) for ext in ext_permitidas):
                raise forms.ValidationError("Solo se permiten imágenes en formato JPG, PNG o WebP.")
            
            img = Image.open(imagen)

            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")

            if img.width > 1200:
                img.thumbnail((1200, 1200))

            print(features.check("webp"))
            buffer = BytesIO()
            img.save(buffer, format='WEBP', quality=75, method=6)

            buffer.seek(0)

            # Crear archivo Django válido
            imagen_optimizada = InMemoryUploadedFile(
                buffer,              # archivo en memoria
                'ImageField',        # nombre del campo (puede ser cualquiera)
                'temp.webp',        # nombre del archivo
                'image/webp',        # tipo MIME
                buffer.getbuffer().nbytes,  # tamaño
                None
            )
            return imagen_optimizada
        return self.instance.imagen 




####################################################### Formularios para la sección Novedades #######################################################

# Formulario para Categorias de noticias
class FormularioCategoriaNoticia(ModelForm):
    class Meta:
        #indicar el modelo del cual se quiere crear un formulario
        model=CategoriaNoticia
        # indicar los campos que debe tener el formulario
        fields=['descripcion','color']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['descripcion'].label ='Nombre de la categoría*'
        self.fields['descripcion'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba la categoria'})
        self.fields['color'].label ='Color de referencia para la categoría*'
        self.fields['color'].widget.attrs.update({'class': 'form-control'})

# Formulario para Noticias
class FormularioNoticia(ModelForm):
    class Meta:
        #indicar el modelo del cual se quiere crear un formulario
        model=Noticia
        # indicar los campos que debe tener el formulario
        fields=['titulo','descripcion','categoria','fecha','direccion','imagen']
        widgets = {
            'fecha': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                },
                format='%Y-%m-%d'
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['titulo'].label ='Título*'
        self.fields['titulo'].widget.attrs.update({'class': 'form-control','label':'Nombre', 'placeholder': ' Escriba el título de la noticia'})
        self.fields['descripcion'].label ='Descripción*'
        self.fields['descripcion'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba el contenido de la noticia'})
        self.fields['categoria'].label ='Categoría'
        self.fields['categoria'].widget.attrs.update({'class': 'form-control'})
        self.fields['fecha'].label ='Fecha*'
        self.fields['fecha'].input_formats = ['%Y-%m-%d']
        self.fields['direccion'].label ='Dirección a archivo u otra página para complementar'
        self.fields['direccion'].widget.attrs.update({'class': 'form-control', 'placeholder':' Escriba el link'})
        self.fields['imagen'].label ='Imagen*'
        self.fields['imagen'].widget.attrs.update({'class': 'form-control',})

    def clean_imagen(self):
        imagen = self.files.get('imagen')
        if imagen:
            ext_permitidas = ['.jpg', '.jpeg', '.png', '.webp']
            if not any(imagen.name.lower().endswith(ext) for ext in ext_permitidas):
                raise forms.ValidationError("Solo se permiten imágenes en formato JPG, PNG o WebP.")
            
            img = Image.open(imagen)

            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")

            if img.width > 1200:
                img.thumbnail((1200, 1200))

            print(features.check("webp"))
            buffer = BytesIO()
            img.save(buffer, format='WEBP', quality=75, method=6)

            buffer.seek(0)

            # Crear archivo Django válido
            imagen_optimizada = InMemoryUploadedFile(
                buffer,              # archivo en memoria
                'ImageField',        # nombre del campo (puede ser cualquiera)
                'temp.webp',        # nombre del archivo
                'image/webp',        # tipo MIME
                buffer.getbuffer().nbytes,  # tamaño
                None
            )
            return imagen_optimizada
        return self.instance.imagen


# Formulario para Categorias de eventos
class FormularioCategoriaEvento(ModelForm):
    class Meta:
        #indicar el modelo del cual se quiere crear un formulario
        model=CategoriaEvento
        # indicar los campos que debe tener el formulario
        fields=['descripcion','color']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['descripcion'].label ='Nombre de la categoría*'
        self.fields['descripcion'].widget.attrs.update({'class': 'form-control','placeholder': ' Escriba la categoria'})
        self.fields['color'].label ='Color de referencia para la categoría*'
        self.fields['color'].widget.attrs.update({'class': 'form-control'})

# Formulario para Eventos
class FormularioEvento(ModelForm):
    class Meta:
        #indicar el modelo del cual se quiere crear un formulario
        model=Evento
        # indicar los campos que debe tener el formulario
        fields=['titulo','descripcion','categoria','fecha','hora','modalidad','lugar','formulario','imagen']
        widgets = {
            'fecha': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                },
                format='%Y-%m-%d'
            ),
            'hora': forms.TimeInput(
                attrs={
                    'class': 'form-control',
                    'type': 'time'
                },
                format='%H:%M'
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['titulo'].label ='Título*'
        self.fields['titulo'].widget.attrs.update({'class': 'form-control', 'placeholder':' Escriba el nombre del evento'})
        self.fields['descripcion'].label ='Descripción*'
        self.fields['descripcion'].widget.attrs.update({'class': 'form-control','placeholder':' Escriba el contenido del evento'})
        self.fields['categoria'].label ='Categoría'
        self.fields['categoria'].widget.attrs.update({'class': 'form-control'})
        self.fields['fecha'].label ='Fecha del evento*'
        self.fields['fecha'].input_formats = ['%Y-%m-%d']
        self.fields['hora'].label ='Hora del evento*'
        self.fields['hora'].input_formats = ['%H:%M']
        self.fields['modalidad'].label ='Modalidad del evento*'
        self.fields['modalidad'].widget.attrs.update({'class': 'form-control'})
        self.fields['lugar'].label ='Lugar o plataforma del evento*'
        self.fields['lugar'].widget.attrs.update({'class': 'form-control', 'placeholder': ' Escriba lugar o plataforma del evento'})
        self.fields['formulario'].label ='Formulario de inscripción'
        self.fields['formulario'].widget.attrs.update({'class': 'form-control', 'placeholder':' Escriba el link de inscripción'})
        self.fields['imagen'].label ='Imagen*'
        self.fields['imagen'].widget.attrs.update({'class': 'form-control',})

    def clean_imagen(self):
        imagen = self.files.get('imagen')
        if imagen:
            ext_permitidas = ['.jpg', '.jpeg', '.png', '.webp']
            if not any(imagen.name.lower().endswith(ext) for ext in ext_permitidas):
                raise forms.ValidationError("Solo se permiten imágenes en formato JPG, PNG o WebP.")
            
            img = Image.open(imagen)

            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")

            if img.width > 1200:
                img.thumbnail((1200, 1200))

            from PIL import features
            print(features.check("webp"))
            buffer = BytesIO()
            img.save(buffer, format='WEBP', quality=75, method=6)

            buffer.seek(0)

            # Crear archivo Django válido
            imagen_optimizada = InMemoryUploadedFile(
                buffer,              # archivo en memoria
                'ImageField',        # nombre del campo (puede ser cualquiera)
                'temp.webp',        # nombre del archivo
                'image/webp',        # tipo MIME
                buffer.getbuffer().nbytes,  # tamaño
                None
            )
            return imagen_optimizada
        return self.instance.imagen

