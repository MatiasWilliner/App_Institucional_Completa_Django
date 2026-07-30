from django.urls import path
from . import views

app_name = 'app_principal'  # para usar {% url 'app_principal:ruta_ejemplo' %}

urlpatterns = [
    path('', views.home, name='home'),
    path('sobre_nosotros', views.sobre_nosostros, name='sobre_nosotros'),
    path('contacto', views.contacto, name='contacto'),
    path('eventos', views.eventos, name='eventos'),
    path('noticias', views.noticias, name='noticias'),
    path('areas', views.areas, name='areas'),
    path('talleres', views.talleres, name='talleres'),
]