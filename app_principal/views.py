import os
import re
import requests

from django.template.loader import render_to_string
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse
from django.shortcuts import redirect, render, get_object_or_404
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from email.mime.image import MIMEImage
from datetime import datetime
from django.utils.html import escape
from django.contrib import messages

from app_gestion.models import Noticia, Evento, CategoriaNoticia, CategoriaEvento, Area, Taller, ImagenExtra




####################################################### Vistas generales #######################################################


# Vista para la página Home
def home(request):
    ultimas_noticias=Noticia.objects.all().order_by('-fecha')[:3]
    eventos=Evento.objects.all().order_by('-fecha')[:3]
    noticias=[]
    for noticia in ultimas_noticias:
        imagen_anterior=noticia.imagen.path if noticia.imagen else None
        if  imagen_anterior and os.path.exists(imagen_anterior):
            noticias.append(noticia)
        else:
            noticia.imagen = None
            noticias.append(noticia) 
    return render(request, 'home.html', {'noticias':noticias,'eventos':eventos})

# Vista para la página Sobre Nosotros
def sobre_nosostros(request):
    return render(request, 'sobre_nosotros.html')

# Vista para la página Contacto
def contacto(request):
    return render(request, 'contacto.html', {"RECAPTCHA_PUBLIC_KEY":settings.RECAPTCHA_PUBLIC_KEY})




####################################################### Vistas para la visualización de noticias #######################################################


# Vista para la página Noticias
def noticias(request):
    ultimas_noticias=Noticia.objects.all().order_by('-fecha')[:3]
    noticias=[]
    for noticia in ultimas_noticias:
        imagen_anterior=noticia.imagen.path if noticia.imagen else None
        if  imagen_anterior and os.path.exists(imagen_anterior):
            noticias.append(noticia)
        else:
            noticia.imagen = None
            noticias.append(noticia)
    return render(request, 'noticias.html', {'noticias':noticias})

# Vista para ver el detalle de la noticia seleccionada
def detalle_noticia(request, id):
    noticia = get_object_or_404(Noticia, id=id)
    return render(request, 'detalle_noticia.html', {'noticia':noticia})

# Vista para armar el filtro de categorias de las noticias
def obtener_categorias_noticias(request):
    categorias = CategoriaNoticia.objects.all().values('id', 'descripcion')
    return JsonResponse(list(categorias), safe=False)

# Vista para filtrar el contenido en la sección noticias mediante AJAX
def filtrar_noticias(request):
    categoria_id = request.GET.get('categoria')
    fecha_desde = request.GET.get('desde')
    fecha_hasta = request.GET.get('hasta')
    page_number = request.GET.get('page', 1)
    
    noticias =Noticia.objects.all().order_by('-fecha')
    ultimas_noticias=noticias[:3]

    if categoria_id:
        noticias = noticias.filter(categoria_id=categoria_id)
    if fecha_desde:
        noticias = noticias.filter(fecha__gte=fecha_desde)
    if fecha_hasta:
        noticias = noticias.filter(fecha__lte=fecha_hasta)

    noticias = noticias.exclude(id__in=[noticia.id for noticia in ultimas_noticias])

    paginator = Paginator(noticias, 10)
    page_obj = paginator.get_page(page_number)

    data = []
    for noticia in page_obj:
        data.append({
            'pk': noticia.pk,
            'titulo': noticia.titulo,
            'descripcion': noticia.descripcion,
            'categoria': noticia.categoria.descripcion if noticia.categoria else "Sin categoría",
            'color_categoria': noticia.categoria.color if noticia.categoria else "#c64d4d",
            'fecha': str(noticia.fecha),
            'imagen_url': noticia.imagen.url if noticia.imagen else ''
        })

    return JsonResponse({
        'noticias': data,
        'has_next': page_obj.has_next(),
        'has_previous': page_obj.has_previous(),
        'num_pages': paginator.num_pages,
        'current_page': page_obj.number,
    })




####################################################### Vistas para la visualización de eventos #######################################################


# Vista para la página Eventos
def eventos(request):
    return render(request, 'eventos.html')

# Vista para armar el filtro de categorias de los eventos
def obtener_categorias_eventos(request):
    eventos = CategoriaEvento.objects.all().values('id', 'descripcion')
    return JsonResponse(list(eventos), safe=False)

# Vista para filtrar el contenido en la sección eventos mediante AJAX
def filtrar_eventos(request):
    categoria_id = request.GET.get('categoria')
    fecha_desde = request.GET.get('desde')
    fecha_hasta = request.GET.get('hasta')
    page_number = request.GET.get('page', 1)
    
    eventos = Evento.objects.all().order_by('-fecha')

    if categoria_id:
        eventos = eventos.filter(categoria_id=categoria_id)
    if fecha_desde:
        eventos = eventos.filter(fecha__gte=fecha_desde)
    if fecha_hasta:
        eventos = eventos.filter(fecha__lte=fecha_hasta)

    paginator = Paginator(eventos, 10)
    page_obj = paginator.get_page(page_number)

    data = []
    for evento in page_obj:
        data.append({
            'pk': evento.pk,
            'titulo': evento.titulo,
            'descripcion': evento.descripcion,
            'categoria': evento.categoria.descripcion if evento.categoria else "Sin categoría",
            'color_categoria': evento.categoria.color if evento.categoria else "#c64d4d",
            'fecha': str(evento.fecha),
            'hora': str(evento.hora),
            'modalidad': evento.modalidad,
            'lugar': evento.lugar,
            'formulario': evento.formulario,
            'imagen_url': evento.imagen.url if evento.imagen else ''
        })

    
    return JsonResponse({
        'eventos': data,
        'has_next': page_obj.has_next(),
        'has_previous': page_obj.has_previous(),
        'num_pages': paginator.num_pages,
        'current_page': page_obj.number,
    })

# Vista para ver los eventos en el calendario
# Se utiliza FullCalendar
def eventos_calendario(request):
    eventos = Evento.objects.all()
    data = []
    for evento in eventos:
        fecha_hora = datetime.combine(evento.fecha, evento.hora).isoformat()
        data.append({
            'title': evento.titulo,
            'start':fecha_hora,
            'url': evento.formulario,
            'color':evento.categoria.color if evento.categoria else "#c64d4d",
            'allDay': False,
            'display': 'list-item'
        })
    return JsonResponse(data, safe=False)




####################################################### istas para la visualización de áreas #######################################################


# Vista para la página Áreas
def areas(request):
    return render(request, 'areas.html')

# Vista para armar las páginas de las áreas
def filtrar_areas(request):
    page_number = request.GET.get('page', 1)

    areas=Area.objects.all()

    paginator = Paginator(areas, 10)
    page_obj = paginator.get_page(page_number)

    data = []
    for area in page_obj:
        data.append({
            'pk': area.pk,
            'nombre': area.nombre,
            'descripcion': area.descripcion,
            'imagen_url': area.imagen.url if area.imagen else ''
        })

    return JsonResponse({
        'areas': data,
        'has_next': page_obj.has_next(),
        'has_previous': page_obj.has_previous(),
        'num_pages': paginator.num_pages,
        'current_page': page_obj.number,
    })




####################################################### Vistas para la visualización de talleres #######################################################


# Vista para la página Talleres
def talleres(request):
    return render(request, 'talleres.html')

# Vista para armar las páginas de los talleres
def filtrar_talleres(request):
    page_number = request.GET.get('page', 1)

    talleres=Taller.objects.all()

    paginator = Paginator(talleres, 10)
    page_obj = paginator.get_page(page_number)

    data = []
    for taller in page_obj:
        data.append({
            'pk': taller.pk,
            'titulo': taller.titulo,
            'descripcion': taller.descripcion,
            'imagen_url': taller.imagen.url if taller.imagen else ''
        })

    return JsonResponse({
        'talleres': data,
        'has_next': page_obj.has_next(),
        'has_previous': page_obj.has_previous(),
        'num_pages': paginator.num_pages,
        'current_page': page_obj.number,
    })

# Vista para ver el detalle del taller seleccionado
def detalle_taller(request, id):
    taller = get_object_or_404(Taller, id=id)
    imagenes=ImagenExtra.objects.all().filter(taller=taller.pk)[:3]
    return render(request, 'detalle_taller.html', {'taller':taller, 'imagenes':imagenes})




####################################################### Vistas para el envío de mails #######################################################


# Vista para el envío de mails de consulta con carga de imagen usando recaptcha
def enviar_mail_personalizado(request):
    # Datos dinámicos
    if request.method == 'POST':

        # Verificar que exista el token
        recaptcha_response = request.POST.get('g-recaptcha-response')
        if not recaptcha_response:
            messages.error(
                request,
                "Completá la verificación de seguridad."
            )
            return redirect('app_principal:contacto')

        # Verificar el reCaptcha
        try:
            r = requests.post(
                'https://www.google.com/recaptcha/api/siteverify',
                data={
                'secret': settings.RECAPTCHA_PRIVATE_KEY,
                'response': recaptcha_response
                },
                timeout=5
            )
            result = r.json()
        except:
            messages.error(
                request,
                "No se pudo verificar la seguridad por un inconveniente técnico. Por favor, intentá nuevamente en unos minutos."
            )
            return redirect('app_principal:contacto')
        if not result.get('success'):
            messages.error(request, "Ocurrió un inconveniente al verificar la seguridad. Intentá nuevamente más tarde.")
            return redirect('app_principal:contacto')

        # Si el captcha es válido, se sigue con la lógica del mail
        nombre_completo=escape(request.POST.get('nombre_completo',''))
        email_usuario = escape(request.POST.get('email',''))
        telefono = escape(request.POST.get('telefono',''))
        consulta=escape(request.POST.get('consulta',''))
        consulta_segura = re.sub(r'https?://\S+', '[enlace removido]', consulta)

        # Renderiza la plantilla con contexto
        html_content = render_to_string('email.html', {
            'nombre': nombre_completo,
            'telefono': telefono,
            'email': email_usuario,
            'consulta': consulta_segura,
            'cid_logo': 'logo_id'
        })

        # Email configurado con HTML
        email = EmailMultiAlternatives(
            subject=f'Consulta del sitio - {nombre_completo}',
            body='Tu cliente de correo no admite HTML.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.DEFAULT_TO_EMAIL],
        )
        ruta_logo = os.path.join(settings.BASE_DIR, 'app_principal','static', 'app_principal', 'images', 'logo.png')
        with open(ruta_logo, 'rb') as img_file:
            imagen = MIMEImage(img_file.read())
            imagen.add_header('Content-ID', '<logo_id>')
            imagen.add_header('Content-Disposition', 'inline', filename='logo.png')
            email.attach(imagen)
        email.attach_alternative(html_content, "text/html")
        if email.send()>0:
            messages.success(request, "Correo enviado correctamente.")
        else:
            messages.error(request, "No se ha podido enviar el correo a causa de un error")
        return redirect('app_principal:contacto')
