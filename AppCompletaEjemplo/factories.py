import factory
import datetime
import io

from django.core.files.uploadedfile import SimpleUploadedFile

from PIL import Image

from app_gestion.models import CategoriaEvento, CategoriaNoticia, Noticia, Evento, Taller, Area, ImagenExtra




############################################# Funciones complementarias #############################################


# Función para crear/simular una imagen para los tests
def crear_imagen_jpg(nombre):
    file = io.BytesIO()
    image = Image.new("RGB", (10, 10), color="red")
    image.save(file, "JPEG")
    file.seek(0)
    return SimpleUploadedFile(nombre, file.read(), content_type="image/jpeg")

# Función para crear/simular un archivo pdf para los tests
def crear_pdf(nombre):
    file = io.BytesIO()
    file.write(b"%PDF-1.4 test pdf")  # Escribimos contenido binario del PDF
    file.seek(0)
    return SimpleUploadedFile(nombre, file.read(), content_type="application/pdf")




############################################# Novedades #############################################


class CategoriaNoticiaFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CategoriaNoticia

    descripcion = "Categoria noticia original"
    color = "#f39c12"


class CategoriaEventoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CategoriaEvento

    descripcion = "Categoria evento original"
    color = "#f39c12"


class NoticiaFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Noticia

    titulo = "Noticia original"
    descripcion = "Esto es una noticia"
    categoria = factory.SubFactory(CategoriaNoticiaFactory)
    fecha = datetime.date.fromisoformat("2025-05-12")

    @factory.lazy_attribute
    def imagen(self):
        return crear_imagen_jpg("noticia_1.webp")


class EventoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Evento

    titulo = "Evento original"
    descripcion = "Esto es un evento"
    formulario = "http://www.google.com/"
    categoria = factory.SubFactory(CategoriaEventoFactory)
    fecha = datetime.date.fromisoformat("2025-05-12")
    hora = "12:15"
    modalidad = "Presencial"
    lugar = "Lugar de ejemplo"

    @factory.lazy_attribute
    def imagen(self):
        return crear_imagen_jpg("evento_1.webp")




############################################# Nuestro tabajo #############################################


class AreaFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Area

    nombre = "Área original"
    descripcion = "Esto es un área"

    @factory.lazy_attribute
    def imagen(self):
        return crear_imagen_jpg("area_1.webp")


class TallerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Taller

    titulo = "Taller original"
    descripcion = "Esto es un taller"
    formulario = "http://www.google.com/"

    @factory.lazy_attribute
    def imagen(self):
        return crear_imagen_jpg("taller_1.webp")


class ImagenExtraFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ImagenExtra

    titulo = "Imagen extra original"
    taller = factory.SubFactory(TallerFactory)

    @factory.lazy_attribute
    def direccion(self):
        return crear_imagen_jpg("imagen_1.webp")

