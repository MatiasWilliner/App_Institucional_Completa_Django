from django.shortcuts import render

from django.conf import settings

def home(request):
    return render(request, 'home.html')

def sobre_nosostros(request):
    return render(request, 'sobre_nosotros.html')

def areas(request):
    return render(request, 'areas.html')

def talleres(request):
    return render(request, 'talleres.html')

def noticias(request):
    return render(request, 'noticias.html')

def detalle_noticias(request):
    return render(request, 'detalle_noticia.html')

def eventos(request):
    return render(request, 'eventos.html')

def contacto(request):
    return render(request, 'contacto.html', {"RECAPTCHA_PUBLIC_KEY":settings.RECAPTCHA_PUBLIC_KEY})

