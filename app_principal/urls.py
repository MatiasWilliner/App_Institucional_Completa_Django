from django.urls import path

from . import views

app_name = 'app_principal'  # para usar {% url 'app_principal:ruta_ejemplo' %}

urlpatterns = [
    path('', views.home, name='home'),
    path('sobre_nosotros', views.sobre_nosostros, name='sobre_nosotros'),
    path('contacto', views.contacto, name='contacto'),
    path('enviar_mail_personalizado', views.enviar_mail_personalizado, name='enviar_mail_personalizado'),

    path('noticias', views.noticias, name='noticias'),
    path('detalle_noticia/<int:id>', views.detalle_noticia, name='detalle_noticia'),
    path('obtener_categorias_noticias', views.obtener_categorias_noticias, name='obtener_categorias_noticias'),
    path('filtrar_noticias', views.filtrar_noticias, name='filtrar_noticias'),

    path('eventos', views.eventos, name='eventos'),
    path('obtener_categorias_eventos', views.obtener_categorias_eventos, name='obtener_categorias_eventos'),
    path('filtrar_eventos', views.filtrar_eventos, name='filtrar_eventos'),
    path('eventos_calendario/', views.eventos_calendario, name='eventos_calendario'),

    path('areas', views.areas, name='areas'),
    path('filtrar_areas', views.filtrar_areas, name='filtrar_areas'),

    path('talleres', views.talleres, name='talleres'),
    path('filtrar_talleres', views.filtrar_talleres, name='filtrar_talleres'),
    path('detalle_taller/<int:id>', views.detalle_taller, name='detalle_taller'),
]