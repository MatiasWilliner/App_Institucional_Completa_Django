from django.urls import path
from django.conf import settings
from django.conf.urls.static import static


from . import views

app_name = 'app_gestion'  # para usar {% url 'app_principal:ruta_ejemplo' %}

urlpatterns = [
    path('iniciar_sesion', views.iniciar_sesion, name='iniciar_sesion'),
    path('cerrar_sesion',views.cerrar_sesion, name='cerrar_sesion'),
    path('menu_gestion_general', views.menu_gestion_general, name='menu_gestion_general'),
    path('menu_novedades', views.menu_novedades,name='menu_novedades'),
    path('menu_nuestro_trabajo', views.menu_nuestro_trabajo, name='menu_nuestro_trabajo'),
    path('submenu_eventos',views.submenu_eventos,name='submenu_eventos'),
    path('submenu_noticias',views.submenu_noticias,name='submenu_noticias'),
    path('submenu_talleres',views.submenu_talleres,name='submenu_talleres'),

    path('listado_categorias_noticias',views.visualizar_listado_categorias_noticias, name='listado_categorias_noticias'),
    path('listado_categorias_noticias_ajax',views.visualizar_listado_categorias_noticias_ajax, name='listado_categorias_noticias_ajax'),
    path('crear_categoria_noticia',views.crear_categoria_noticia, name='crear_categoria_noticia'),
    path('editar_categoria_noticia/<int:id>',views.editar_categoria_noticia, name='editar_categoria_noticia'),
    path('eliminar_categoria_noticia/<int:id>',views.eliminar_categoria_noticia, name='eliminar_categoria_noticia'),

    path('listado_noticias',views.visualizar_listado_noticias, name='listado_noticias'),
    path('listado_noticias_ajax',views.visualizar_listado_noticias_ajax, name='listado_noticias_ajax'),
    path('crear_noticia',views.crear_noticia, name='crear_noticia'),
    path('editar_noticia/<int:id>',views.editar_noticia, name='editar_noticia'),
    path('eliminar_noticia/<int:id>',views.eliminar_noticia, name='eliminar_noticia'), 

    path('listado_categorias_eventos',views.visualizar_listado_categorias_eventos, name='listado_categorias_eventos'),
    path('listado_categorias_eventos_ajax',views.visualizar_listado_categorias_eventos_ajax, name='listado_categorias_eventos_ajax'),
    path('crear_categoria_evento',views.crear_categoria_evento, name='crear_categoria_evento'),
    path('editar_categoria_evento/<int:id>',views.editar_categoria_evento, name='editar_categoria_evento'),
    path('eliminar_categoria_evento/<int:id>',views.eliminar_categoria_evento, name='eliminar_categoria_evento'),

    path('listado_eventos',views.visualizar_listado_eventos, name='listado_eventos'),
    path('listado_eventos_ajax',views.visualizar_listado_eventos_ajax, name='listado_eventos_ajax'),
    path('crear_evento',views.crear_evento, name='crear_evento'),
    path('editar_evento/<int:id>',views.editar_evento, name='editar_evento'),
    path('eliminar_evento/<int:id>',views.eliminar_evento, name='eliminar_evento'), 

    path('listado_areas',views.visualizar_listado_areas, name='listado_areas'),
    path('listado_areas_ajax',views.visualizar_listado_areas_ajax, name='listado_areas_ajax'),
    path('crear_area',views.crear_area, name='crear_area'),
    path('editar_area/<int:id>',views.editar_area, name='editar_area'),
    path('eliminar_area/<int:id>',views.eliminar_area, name='eliminar_area'),

    path('listado_talleres',views.visualizar_listado_talleres, name='listado_talleres'),
    path('listado_talleres_ajax',views.visualizar_listado_talleres_ajax, name='listado_talleres_ajax'),
    path('crear_taller',views.crear_taller, name='crear_taller'),
    path('editar_taller/<int:id>',views.editar_taller, name='editar_taller'),
    path('eliminar_taller/<int:id>',views.eliminar_taller, name='eliminar_taller'),

    path('listado_imagenes',views.visualizar_listado_imagenes, name='listado_imagenes'),
    path('listado_imagenes_ajax',views.visualizar_listado_imagenes_ajax, name='listado_imagenes_ajax'),
    path('crear_imagen',views.crear_imagen, name='crear_imagen'),
    path('editar_imagen/<int:id>',views.editar_imagen, name='editar_imagen'),
    path('eliminar_imagen/<int:id>',views.eliminar_imagen, name='eliminar_imagen'),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)