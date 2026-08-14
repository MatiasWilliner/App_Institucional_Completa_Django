from django.contrib import admin
from django.urls import path, include
from django.contrib.sitemaps.views import sitemap
from django.views.generic import TemplateView

from app_principal.sitemaps import StaticViewSitemap
from app_gestion.admin import sitio_administracion_personalizado


sitemaps = {
    'static': StaticViewSitemap,
}

urlpatterns = [
    path('admin/', sitio_administracion_personalizado.urls),
    path('', include('app_principal.urls')),  
    path('', include('app_gestion.urls')), 
    path('sitemap.xml', sitemap, {'sitemaps':sitemaps}, name='sitemap'),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),

]
