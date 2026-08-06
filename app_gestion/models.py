from datetime import date
from django.db import models


####################################################### Modelos sección Novedades #######################################################

# Modelo Categoria de noticia
class CategoriaNoticia(models.Model):
    COLORES_CHOICES = [
        ("#c64d4d", "Rojo ladrillo"),
        ("#d19e46", "Mostaza"),
        ("#1f5d7e", "Azul petróleo"),
        ("#4CAF50", "Verde"),
        ("#bdc3c7", "Gris claro"),
        ("#d2b4de", "Lila claro"),
        ("#2c3e50", "Gris oscuro"),
        ("#e67e22", "Naranja fuerte"),
        ("#8e44ad", "Violeta oscuro"),
        ("#16a085", "Verde azulado"),
        ("#34495e", "Azul grisáceo"),
        ("#e74c3c", "Rojo fuerte"),
        ("#2980b9", "Azul intenso"),
        ("#f39c12", "Amarillo dorado"),
    ]
    descripcion=models.CharField(max_length=80)
    color=models.CharField(max_length=7, choices=COLORES_CHOICES, default="#2CA9A1")
    def __str__(self):
        return self.descripcion

# Modelo Noticia
class Noticia(models.Model):
    titulo=models.CharField(max_length=500)
    descripcion=models.TextField()
    categoria=models.ForeignKey(CategoriaNoticia, models.SET_NULL, null=True, blank=True )
    fecha=models.DateField(default=date.today)
    direccion=models.URLField(null=True, blank=True)
    imagen=models.ImageField(upload_to='noticias/')

# Modelo Categoria de evento
class CategoriaEvento(models.Model):
    COLORES_CHOICES = [
        ("#c64d4d", "Rojo ladrillo"),
        ("#d19e46", "Mostaza"),
        ("#1f5d7e", "Azul petróleo"),
        ("#4CAF50", "Verde"),
        ("#bdc3c7", "Gris claro"),
        ("#d2b4de", "Lila claro"),
        ("#2c3e50", "Gris oscuro"),
        ("#e67e22", "Naranja fuerte"),
        ("#8e44ad", "Violeta oscuro"),
        ("#16a085", "Verde azulado"),
        ("#34495e", "Azul grisáceo"),
        ("#e74c3c", "Rojo fuerte"),
        ("#2980b9", "Azul intenso"),
        ("#f39c12", "Amarillo dorado"),
    ]
    descripcion=models.CharField(max_length=80)
    color=models.CharField(max_length=7, choices=COLORES_CHOICES, default="#c64d4d")
    def __str__(self):
        return self.descripcion

# Modelo Evento    
class Evento(models.Model):
    MODALIDAD = [
        ('Presencial', 'Presencial'),
        ('Virtual', 'Virtual'),
    ]
    titulo=models.CharField(max_length=500)
    descripcion=models.TextField()
    formulario=models.URLField(null=True, blank=True)
    categoria=models.ForeignKey(CategoriaEvento, models.SET_NULL, null=True, blank=True )
    fecha=models.DateField(default=date.today)
    hora=models.TimeField()
    modalidad=models.CharField(max_length=100, choices=MODALIDAD, default="")
    lugar=models.CharField(max_length=300)
    imagen=models.ImageField(upload_to='eventos/')

    
####################################################### Modelos sección Nuestro Trabajo #######################################################

# Modelo Taller
class Taller(models.Model):
    titulo=models.CharField(max_length=500)
    descripcion=models.TextField()
    imagen=models.ImageField(upload_to='taller/')
    formulario=models.URLField(null=True, blank=True)
    def __str__(self):
        return self.titulo

# Modelo Imagen extra del taller
class ImagenExtra(models.Model):
    titulo=models.CharField(max_length=500)
    direccion=models.ImageField(upload_to='taller/imagenes_extra/')
    taller=models.ForeignKey(Taller, models.SET_NULL, null=True, blank=True)
    
# Modelo Área
class Area(models.Model):
    nombre=models.CharField(max_length=500)
    descripcion=models.TextField()
    imagen=models.ImageField(upload_to='area/')