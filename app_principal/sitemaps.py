from django.contrib.sitemaps import Sitemap
from django.urls import reverse

# Basicamente, Django llama a items() y obtiene el listado de páginas. Por cada una usa location() y 
# genera la URL. Finalmente arma el XML

# Crea una clase que hereda de Sitemap. Esta clase define qué URLs van a aparecer en el sitemap
class StaticViewSitemap(Sitemap):
    # Indica la importancia de esas páginas (valor entre 0.0 y 1.0)
    priority = 0.9
    # Indica cada cuánto cambia el contenido
    changefreq = "weekly"

    # Lista con las páginas estáticas del sitio para incluir en el sitemap. Usa el nombre definido en urls.py de la app
    def items(self):
        return ['app_principal:home', 'app_principal:sobre_nosotros', 'app_principal:areas', 'app_principal:talleres', 'app_principal:noticias', 'app_principal:eventos', 'app_principal:contacto',]

    #Convierte cada item en una URL real
    def location(self, item):
        return reverse(item)
    
    # Django llama a items() y obtiene el listado de páginas. Por cada una usa location() y 
    # genera la URL. Finalmente arma el XML