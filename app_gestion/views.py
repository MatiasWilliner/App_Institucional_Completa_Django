from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
import os

from .models import CategoriaNoticia, Noticia, CategoriaEvento, Evento, Area, Taller, ImagenExtra
from .forms import FormularioCategoriaNoticia, FormularioNoticia, FormularioCategoriaEvento, FormularioEvento, FormularioArea, FormularioTaller, FormularioImagenExtra




####################################################### Vistas para la gestión de usuarios #######################################################


# Vista que permite iniciar la sesión con un usuario previamente creado
def iniciar_sesion(request):
    if request.method == 'GET':
        return render(request, "iniciar_sesion.html", {'form': AuthenticationForm})
    else:
        try:
            form = AuthenticationForm(data=request.POST)
            if form.is_valid():
                usuario = authenticate(request, username=request.POST['username'], password=request.POST['password'])
                login(request, usuario)
                return redirect('app_gestion:menu_gestion_general')
            else:
                messages.error(request, "El usuario o la contraseña son incorrectos.")
                return redirect('app_gestion:iniciar_sesion')
        except Exception as e:
            messages.error(request, f'Ocurrió un error inesperado: {str(e)}')
            return redirect('app_gestion:iniciar_sesion')     

# Vista que permite cerrar la sesión.
@login_required(redirect_field_name=None)
def cerrar_sesion(request):
    logout(request)
    messages.success(request, "Sesión cerrada correctamente.")
    return redirect('app_gestion:iniciar_sesion')




####################################################### Vistas de navegación del panel de edición #######################################################


# Vista que al iniciar sesión redirige al panel de edición
@login_required(redirect_field_name=None)
def menu_gestion_general(request):
    return render(request, "menu_gestion_general.html",{})

# Vista que al elegir la card nuestro trabajo lleva al menú de dicha sección
@login_required(redirect_field_name=None)
def menu_nuestro_trabajo(request):
    return render(request, "nuestro_trabajo/menu_nuestro_trabajo.html",{})

# Vista que al elegir la card novedades lleva al menú de dicha sección
@login_required(redirect_field_name=None)
def menu_novedades(request):
    return render(request, "novedades/menu_novedades.html",{})

# Vista que al elegir la card talleres lleva al submenú de dicha sección
@login_required(redirect_field_name=None)
def submenu_talleres(request):
    return render(request, "nuestro_trabajo/submenu_talleres.html",{})

# Vista que al elegir la card eventos lleva al submenú de dicha sección
@login_required(redirect_field_name=None)
def submenu_eventos(request):
    return render(request, "novedades/submenu_eventos.html",{})

# Vista que al elegir la card noticias lleva al submenú de dicha sección
@login_required(redirect_field_name=None)
def submenu_noticias(request):
    return render(request, "novedades/submenu_noticias.html",{})




####################################################### Vistas para la sección "Novedades" #######################################################


## CRUD Categorias de noticias

# Vista para la tabla categorias de noticias
@login_required
def visualizar_listado_categorias_noticias(request):
    categorias = CategoriaNoticia.objects.all()
    form = FormularioCategoriaNoticia()
    return render(request, "novedades/abm_categorias_noticias.html", {
        'form': form,
        'categorias': categorias
    })

# Vista para la tabla categorias de noticias usando ajax
@login_required
def visualizar_listado_categorias_noticias_ajax(request):
    categorias = CategoriaNoticia.objects.all()
    data = []
    for categoria in categorias:
        data.append({
            'pk': categoria.pk,
            'descripcion': categoria.descripcion,
            'color': categoria.get_color_display(),
        })
    return JsonResponse(data, safe=False)

# Vista para crear una categoria de noticia
@login_required
def crear_categoria_noticia(request):
    if request.method == 'POST':
        form = FormularioCategoriaNoticia(request.POST, request.FILES)
        if form.is_valid():
            try:
                form.save()
                return JsonResponse({'success': True, 'mensaje': 'Categoria creada con éxito.'})
            except Exception as e:
                return JsonResponse({'success': False, 'mensaje': f'Error al crear la categoria: {str(e)}'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo cargar la categoria. Complete todos los campos correctamente'})
    else:
        try:
            form = FormularioCategoriaNoticia()
            return render(request, 'modal_creacion.html', {'form': form, 'titulo': 'Cargar categoria para noticia','action_url': reverse('app_gestion:crear_categoria_noticia')})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de creación: {str(e)}'})         

# Vista para editar una categoria de noticia
@login_required
def editar_categoria_noticia(request, id):
    try:
        categoria = get_object_or_404(CategoriaNoticia, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la categoria: {str(e)}'}, status=404)
    
    if request.method=='POST':
        form=FormularioCategoriaNoticia(request.POST, request.FILES, instance=categoria)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'mensaje': 'Categoria modificada con éxito.'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo actualizar la categoria. Asegúrece de colocar valores válidos'})
    else:
        try:
            form = FormularioCategoriaNoticia(instance=categoria)
            return render(request, 'modal_edicion.html', {
                'objeto':categoria,
                'form': form,
                'titulo': 'Editar categoria de noticia'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de edición: {str(e)}'})

# Vista para eliminar una categoria de noticia
@login_required
def eliminar_categoria_noticia(request, id):
    try:
        categoria = get_object_or_404(CategoriaNoticia, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la categoria: {str(e)}'}, status=404)
    
    if request.method == 'POST':
        try:
            categoria.delete()
            return JsonResponse({'success': True, 'mensaje': 'Categoria eliminada con éxito.'})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al eliminar la categoria del sistema: {str(e)}'})
    else:
        try:
            return render(request, 'modal_eliminacion.html', {
                'objeto': categoria,
                'form': FormularioCategoriaNoticia(instance=categoria),
                'titulo': 'Eliminar categoria',
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de eliminación: {str(e)}'})
       

## CRUD Noticias

# Vista para la tabla de noticias
@login_required
def visualizar_listado_noticias(request):

    # Petición normal: devolver plantilla HTML
    noticias = Noticia.objects.all().order_by('-fecha')
    form = FormularioNoticia()
    return render(request, "novedades/abm_noticias.html", {
        'form': form,
        'noticias': noticias
    })

# Vista para la tabla de noticias usando AJAX
@login_required
def visualizar_listado_noticias_ajax(request):
    noticias = Noticia.objects.all().order_by('-fecha')
    data = []
    for noticia in noticias:
        data.append({
            'pk': noticia.pk,
            'titulo': noticia.titulo,
            'descripcion': noticia.descripcion,
            'categoria': noticia.categoria.descripcion if noticia.categoria else "Sin categoría",
            'imagen_url': noticia.imagen.url if noticia.imagen else "",
            'fecha': noticia.fecha,
            'direccion':noticia.direccion if noticia.direccion else "Sin dirección"
        })
    return JsonResponse(data, safe=False)

# Vista para crear una noticia
@login_required
def crear_noticia(request):
    if request.method == 'POST':
        form = FormularioNoticia(request.POST, request.FILES)
        if form.is_valid():
            try:
                noticia = form.save(commit=False)
                imagen = form.cleaned_data.get('imagen')
                if imagen:
                    noticia.imagen = None
                    noticia.save()
                    nuevo_nombre = f"noticia_{noticia.id}.webp"
                    imagen.name = nuevo_nombre
                    noticia.imagen = imagen
                noticia.save()
                return JsonResponse({'success': True, 'mensaje': 'Noticia creada con éxito.'})
            except Exception as e:
                return JsonResponse({'success': False, 'mensaje': f'Error al crear la noticia: {str(e)}'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo crear la noticia. Complete todos los campos correctamente'})
    else:
        try:
            form = FormularioNoticia()
            return render(request, 'modal_creacion.html', {'form': form, 'titulo': 'Cargar noticia','action_url': reverse('app_gestion:crear_noticia')})  
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de creación: {str(e)}'})       
    
# Vista para editar una noticia
@login_required
def editar_noticia(request, id):
    try:
        noticia = get_object_or_404(Noticia, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la imagen: {str(e)}'}, status=404)
    
    if request.method=='POST':
        imagen_anterior = noticia.imagen.path if noticia.imagen else None
        nueva_imagen = request.FILES.get('imagen', None)
        form=FormularioNoticia(request.POST, request.FILES, instance=noticia)
        if form.is_valid():
            noticia = form.save(commit=False)
            if nueva_imagen:
                nueva_imagen = form.cleaned_data.get('imagen')
                # Eliminar imagen anterior si existe físicamente
                if imagen_anterior and os.path.exists(imagen_anterior):
                    try:
                        os.remove(imagen_anterior)
                    except Exception:
                        return JsonResponse({'success': False, 'mensaje': 'Error al eliminar la imagen anterior'})

                # Guardar la nueva imagen con nombre personalizado
                nueva_imagen.name = f"noticia_{noticia.id}.webp"
                noticia.imagen = nueva_imagen

            noticia.save()
            return JsonResponse({'success': True, 'mensaje': 'Noticia modificada con éxito.'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo actualizar la noticia. Asegúrece de colocar valores válidos'})
    else:
        try:
            form = FormularioNoticia(instance=noticia)
            return render(request, 'modal_edicion.html', {
                'objeto':noticia,
                'form': form,
                'titulo': 'Editar Noticia'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de edición: {str(e)}'})
        
# Vista para eliminar una noticia
@login_required
def eliminar_noticia(request, id):
    try:
        noticia = get_object_or_404(Noticia, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la imagen: {str(e)}'}, status=404)
    
    if request.method == 'POST':
        try:
            if noticia.imagen and os.path.isfile(noticia.imagen.path):
                os.remove(noticia.imagen.path)
            noticia.delete()
            return JsonResponse({'success': True, 'mensaje': 'Noticia eliminada con éxito.'})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al eliminar la noticia del sistema: {str(e)}'})
    else:
        try:
            return render(request, 'modal_eliminacion.html', {
                'objeto': noticia,
                'form': FormularioNoticia(instance=noticia),
                'titulo': 'Eliminar noticia',
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de eliminación: {str(e)}'})
    

## CRUD Categorias de eventos

# Vista para la tabla categorias de eventos
@login_required
def visualizar_listado_categorias_eventos(request):
    categorias = CategoriaEvento.objects.all()
    form = FormularioCategoriaEvento()
    return render(request, "novedades/abm_categorias_eventos.html", {
        'form': form,
        'categorias': categorias
    })

# Vista para la tabla categorias de eventos usando ajax
@login_required
def visualizar_listado_categorias_eventos_ajax(request):
    categorias = CategoriaEvento.objects.all()
    data = []
    for categoria in categorias:
        data.append({
            'pk': categoria.pk,
            'descripcion': categoria.descripcion,
            'color': categoria.get_color_display(),
        })
    return JsonResponse(data, safe=False)

# Vista para crear una categoria de evento
@login_required
def crear_categoria_evento(request):
    if request.method == 'POST':
        form = FormularioCategoriaEvento(request.POST, request.FILES)
        if form.is_valid():
            try:
                form.save()
                return JsonResponse({'success': True, 'mensaje': 'Categoria creada con éxito.'})
            except Exception as e:
                return JsonResponse({'success': False, 'mensaje': f'Error al crear la categoria: {str(e)}'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo cargar la categoria. Complete todos los campos correctamente'})
    else:
        try:
            form = FormularioCategoriaEvento()
            return render(request, 'modal_creacion.html', {'form': form, 'titulo': 'Cargar categoria para evento','action_url': reverse('app_gestion:crear_categoria_evento')})  
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de creación: {str(e)}'})       

# Vista para editar una categoria de evento
@login_required
def editar_categoria_evento(request, id):
    try:
        categoria = get_object_or_404(CategoriaEvento, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la categoria: {str(e)}'}, status=404)
    
    if request.method=='POST':
        form=FormularioCategoriaEvento(request.POST, request.FILES, instance=categoria)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'mensaje': 'Categoria modificada con éxito.'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo actualizar la categoria. Asegúrece de colocar valores válidos'})
    else:
        try:
            form = FormularioCategoriaEvento(instance=categoria)
            return render(request, 'modal_edicion.html', {
                'objeto':categoria,
                'form': form,
                'titulo': 'Editar categoria de evento'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de edición: {str(e)}'})

# Vista para eliminar una categoria de evento
@login_required
def eliminar_categoria_evento(request, id):
    try:
        categoria = get_object_or_404(CategoriaEvento, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la categoria: {str(e)}'}, status=404)
    
    if request.method == 'POST':
        try:
            categoria.delete()
            return JsonResponse({'success': True, 'mensaje': 'Categoria eliminada con éxito.'})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al eliminar la categoria del sistema: {str(e)}'})
    else:
        try:
            return render(request, 'modal_eliminacion.html', {
                'objeto': categoria,
                'form': FormularioCategoriaEvento(instance=categoria),
                'titulo': 'Eliminar categoria',
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de eliminación: {str(e)}'})
   

## CRUD Eventos

# Vista para la tabla de eventos
@login_required
def visualizar_listado_eventos(request):

    # Petición normal: devolver plantilla HTML
    eventos = Evento.objects.all().order_by('-fecha')
    form = FormularioEvento()
    return render(request, "novedades/abm_eventos.html", {
        'form': form,
        'eventos': eventos
    })

# Vista para la tabla de eventos usando AJAX
@login_required
def visualizar_listado_eventos_ajax(request):
    eventos = Evento.objects.all().order_by('-fecha')
    data = []
    for evento in eventos:
        data.append({
            'pk': evento.pk,
            'titulo': evento.titulo,
            'descripcion': evento.descripcion,
            'categoria': evento.categoria.descripcion if evento.categoria else "Sin categoría",
            'imagen_url': evento.imagen.url if evento.imagen else "",
            'fecha': evento.fecha,
            'hora': evento.hora,
            'modalidad': evento.modalidad,
            'lugar': evento.lugar,
            'formulario': evento.formulario if evento.formulario else "Sin formulario",
        })
    return JsonResponse(data, safe=False)

# Vista para crear un evento
@login_required
def crear_evento(request):
    if request.method == 'POST':
        form = FormularioEvento(request.POST, request.FILES)
        if form.is_valid():
            try:
                evento = form.save(commit=False)
                imagen = form.cleaned_data.get('imagen')
                if imagen:
                    evento.imagen = None
                    evento.save()
                    nuevo_nombre = f"evento_{evento.id}.webp"
                    imagen.name = nuevo_nombre
                    evento.imagen = imagen
                evento.save()
                return JsonResponse({'success': True, 'mensaje': 'Evento creado con éxito.'})
            except Exception as e:
                return JsonResponse({'success': False, 'mensaje': f'Error al crear el evento: {str(e)}'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo crear el evento. Complete todos los campos correctamente'})
    else:
        try:
            form = FormularioEvento()
            return render(request, 'modal_creacion.html', {'form': form, 'titulo': 'Cargar evento','action_url': reverse('app_gestion:crear_evento')})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de creación: {str(e)}'})         
   
# Vista para editar un evento
@login_required
def editar_evento(request, id):
    try:
        evento = get_object_or_404(Evento, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la imagen: {str(e)}'}, status=404)
    
    if request.method=='POST':
        imagen_anterior = evento.imagen.path if evento.imagen else None
        nueva_imagen = request.FILES.get('imagen')
        form=FormularioEvento(request.POST, request.FILES, instance=evento)
        if form.is_valid():
            evento = form.save(commit=False)
            if nueva_imagen:
                nueva_imagen = form.cleaned_data.get('imagen')
                # Eliminar imagen anterior si existe físicamente
                if imagen_anterior and os.path.exists(imagen_anterior):
                    try:
                        os.remove(imagen_anterior)
                    except Exception:
                        return JsonResponse({'success': False, 'mensaje': 'Error al eliminar la imagen anterior'})

                # Guardar la nueva imagen con nombre personalizado
                nueva_imagen.name = f"evento_{evento.id}.webp"
                evento.imagen = nueva_imagen

            evento.save()
            return JsonResponse({'success': True, 'mensaje': 'Evento modificado con éxito.'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo actualizar el evento. Asegúrece de colocar valores válidos'})
    else:
        try:
            form = FormularioEvento(instance=evento)
            return render(request, 'modal_edicion.html', {
                'objeto':evento,
                'form': form,
                'titulo': 'Editar Evento'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de edición: {str(e)}'})
        
# Vista para eliminar un evento
@login_required
def eliminar_evento(request, id):
    try:
        evento = get_object_or_404(Evento, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la imagen: {str(e)}'}, status=404)
    
    if request.method == 'POST':
        try:
            if evento.imagen and os.path.isfile(evento.imagen.path):
                os.remove(evento.imagen.path)
            evento.delete()
            return JsonResponse({'success': True, 'mensaje': 'Evento eliminado con éxito.'})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al eliminar el evento del sistema: {str(e)}'})
    else:
        try:
            return render(request, 'modal_eliminacion.html', {
                'objeto': evento,
                'form': FormularioEvento(instance=evento),
                'titulo': 'Eliminar evento',
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de eliminación: {str(e)}'})




####################################################### Vistas para la sección "Nuestro Trabajo" #######################################################


## CRUD Áreas

# Vista para la tabla áreas
@login_required
def visualizar_listado_areas(request):
    areas = Area.objects.all()
    form = FormularioArea()
    return render(request, "nuestro_trabajo/abm_areas.html", {
        'form': form,
        'areas': areas
    })

# Vista para la tabla áreas usando ajax
@login_required
def visualizar_listado_areas_ajax(request):
    areas = Area.objects.all()
    data = []
    for area in areas:
        data.append({
            'pk': area.pk,
            'nombre': area.nombre,
            'descripcion': area.descripcion,
            'imagen_url': area.imagen.url if area.imagen else "",
        })
    return JsonResponse(data, safe=False)

# Vista para crear un área
@login_required
def crear_area(request):
    if request.method == 'POST':
        form = FormularioArea(request.POST, request.FILES)
        if form.is_valid():
            try:
                area = form.save(commit=False)
                imagen = form.cleaned_data.get('imagen')
                if imagen:
                    area.imagen = None
                    area.save()
                    nuevo_nombre = f"area_{area.id}.webp"
                    imagen.name = nuevo_nombre
                    area.imagen = imagen
                area.save()
                return JsonResponse({'success': True, 'mensaje': 'Área creada con éxito.'})
            except Exception as e:
                return JsonResponse({'success': False, 'mensaje': f'Error al crear el área: {str(e)}'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo crear el área. Complete todos los campos correctamente'})
    else:
        try:
            form = FormularioArea()
            return render(request, 'modal_creacion.html', {'form': form, 'titulo': 'Cargar área','action_url': reverse('app_gestion:crear_area')})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de creación: {str(e)}'})         
 
# Vista para editar un área
@login_required
def editar_area(request, id):
    try:
        area = get_object_or_404(Area, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar el área: {str(e)}'}, status=404)
    
    if request.method=='POST':
        imagen_anterior = area.imagen.path if area.imagen else None
        nueva_imagen = request.FILES.get('imagen')
        form=FormularioArea(request.POST, request.FILES, instance=area)
        if form.is_valid():
            area = form.save(commit=False)
            if nueva_imagen:
                nueva_imagen = form.cleaned_data.get('imagen')
                # Eliminar imagen anterior si existe físicamente
                if imagen_anterior and os.path.exists(imagen_anterior):
                    try:
                        os.remove(imagen_anterior)
                    except Exception:
                        return JsonResponse({'success': False, 'mensaje': 'Error al eliminar la imagen anterior'})

                # Guardar la nueva imagen con nombre personalizado
                nueva_imagen.name = f"area_{area.id}.webp"
                area.imagen = nueva_imagen

            area.save()
            return JsonResponse({'success': True, 'mensaje': 'Área modificada con éxito.'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo actualizar el área. Asegúrece de colocar valores válidos'})
    else:
        try:
            form = FormularioArea(instance=area)
            return render(request, 'modal_edicion.html', {
                'objeto':area,
                'form': form,
                'titulo': 'Editar Área'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de edición: {str(e)}'})
        
# Vista para eliminar un área
@login_required
def eliminar_area(request, id):
    try:
        area = get_object_or_404(Area, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar el área: {str(e)}'}, status=404)
    
    if request.method == 'POST':
        try:
            if area.imagen and os.path.isfile(area.imagen.path):
                os.remove(area.imagen.path)
            area.delete()
            return JsonResponse({'success': True, 'mensaje': 'Área eliminado con éxito.'})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al eliminar el área del sistema: {str(e)}'})
    else:
        try:
            return render(request, 'modal_eliminacion.html', {
                'objeto': area,
                'form': FormularioArea(instance=area),
                'titulo': 'Eliminar área',
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de eliminación: {str(e)}'})


## CRUD Talleres

# Vista para la tabla talleres
@login_required
def visualizar_listado_talleres(request):
    talleres = Taller.objects.all()
    form = FormularioTaller()
    return render(request, "nuestro_trabajo/abm_talleres.html", {
        'form': form,
        'talleres': talleres
    })

# Vista para la tabla talleres usando ajax
@login_required
def visualizar_listado_talleres_ajax(request):
    talleres = Taller.objects.all()
    data = []
    for taller in talleres:
        data.append({
            'pk': taller.pk,
            'titulo': taller.titulo,
            'descripcion': taller.descripcion,
            'imagen_url': taller.imagen.url if taller.imagen else "",
        })
    return JsonResponse(data, safe=False)

# Vista para crear un taller
@login_required
def crear_taller(request):
    if request.method == 'POST':
        form = FormularioTaller(request.POST, request.FILES)
        if form.is_valid():
            try:
                taller = form.save(commit=False)
                imagen = form.cleaned_data.get('imagen')
                if imagen:
                    taller.imagen = None
                    taller.save()
                    nuevo_nombre = f"taller_{taller.id}.webp"
                    imagen.name = nuevo_nombre
                    taller.imagen = imagen
                taller.save()
                return JsonResponse({'success': True, 'mensaje': 'Taller creado con éxito.'})
            except Exception as e:
                return JsonResponse({'success': False, 'mensaje': f'Error al crear el taller: {str(e)}'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo crear el taller. Complete todos los campos correctamente'})
    else:
        try:
            form = FormularioTaller()
            return render(request, 'modal_creacion.html', {'form': form, 'titulo': 'Cargar taller','action_url': reverse('app_gestion:crear_taller')})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de creación: {str(e)}'})         

# Vista para editar un taller
@login_required
def editar_taller(request, id):
    try:
        taller = get_object_or_404(Taller, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar el taller: {str(e)}'}, status=404)
    
    if request.method=='POST':
        imagen_anterior = taller.imagen.path if taller.imagen else None
        nueva_imagen = request.FILES.get('imagen')
        form=FormularioTaller(request.POST, request.FILES, instance=taller)
        if form.is_valid():
            taller = form.save(commit=False)
            if nueva_imagen:
                nueva_imagen = form.cleaned_data.get('imagen')
                # Eliminar imagen anterior si existe físicamente
                if imagen_anterior and os.path.exists(imagen_anterior):
                    try:
                        os.remove(imagen_anterior)
                    except Exception:
                        return JsonResponse({'success': False, 'mensaje': 'Error al eliminar la imagen anterior'})

                # Guardar la nueva imagen con nombre personalizado
                nueva_imagen.name = f"taller_{taller.id}.webp"
                taller.imagen = nueva_imagen

            taller.save()
            return JsonResponse({'success': True, 'mensaje': 'Taller modificado con éxito.'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo actualizar el taller. Asegúrece de colocar valores válidos'})
    else:
        try:
            form = FormularioTaller(instance=taller)
            return render(request, 'modal_edicion.html', {
                'objeto':taller,
                'form': form,
                'titulo': 'Editar Taller'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de edición: {str(e)}'})
        
# Vista para eliminar un taller
@login_required
def eliminar_taller(request, id):
    try:
        taller = get_object_or_404(Taller, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar el taller: {str(e)}'}, status=404)
    
    if request.method == 'POST':
        try:
            if taller.imagen and os.path.isfile(taller.imagen.path):
                os.remove(taller.imagen.path)
            taller.delete()
            return JsonResponse({'success': True, 'mensaje': 'Taller eliminado con éxito.'})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al eliminar el taller del sistema: {str(e)}'})
    else:
        try:
            return render(request, 'modal_eliminacion.html', {
                'objeto': taller,
                'form': FormularioTaller(instance=taller),
                'titulo': 'Eliminar taller',
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de eliminación: {str(e)}'})


## CRUD Imágenes extra

# Vista para la tabla de imágenes extra
@login_required
def visualizar_listado_imagenes(request):

    # Petición normal: devolver plantilla HTML
    imagenes = ImagenExtra.objects.all()
    form = FormularioImagenExtra()
    return render(request, "nuestro_trabajo/abm_imagenes.html", {
        'form': form,
        'imagenes': imagenes
    })

# Vista para la tabla imágenes usando ajax
@login_required
def visualizar_listado_imagenes_ajax(request):
    imagenes = ImagenExtra.objects.all()
    data = []
    for imagen in imagenes:
        data.append({
            'pk': imagen.pk,
            'titulo': imagen.titulo,
            'taller': imagen.taller.titulo if imagen.taller else "Sin evento",
            'imagen_url': imagen.direccion.url if imagen.direccion else "",
        })
    return JsonResponse(data, safe=False)

# Vista para cargar una imagen
@login_required
def crear_imagen(request):
    if request.method == 'POST':
        form = FormularioImagenExtra(request.POST, request.FILES)
        if form.is_valid():
            try:
                imagen = form.save(commit=False)
                direccion = form.cleaned_data.get('direccion')
                if direccion:
                    imagen.direccion = None
                    imagen.save()
                    nuevo_nombre = f"imagen_{imagen.id}.webp"
                    direccion.name = nuevo_nombre
                    imagen.direccion = direccion
                imagen.save()
                return JsonResponse({'success': True, 'mensaje': 'Imagen cargada con éxito.'})
            except Exception as e:
                return JsonResponse({'success': False, 'mensaje': f'Error al cargar la imagen: {str(e)}'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo cargar la imagen. Complete todos los campos correctamente'})
    else:
        try:
            form = FormularioImagenExtra()
            return render(request, 'modal_creacion.html', {'form': form, 'titulo': 'Cargar imagen','action_url': reverse('app_gestion:crear_imagen')})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de creación: {str(e)}'})         

# Vista para editar una imagen
@login_required
def editar_imagen(request, id):
    try:
        imagen = get_object_or_404(ImagenExtra, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la imagen: {str(e)}'}, status=404)
    
    if request.method=='POST':
        archivo_anterior = imagen.direccion.path if imagen.direccion else None
        archivo_nuevo = request.FILES.get('direccion')
        form=FormularioImagenExtra(request.POST, request.FILES, instance=imagen)
        if form.is_valid():
            imagen = form.save(commit=False)
            if archivo_nuevo:
                archivo_nuevo = form.cleaned_data.get('direccion')
                # Eliminar imagen anterior si existe físicamente
                if archivo_anterior and os.path.exists(archivo_anterior):
                    try:
                        os.remove(archivo_anterior)
                    except Exception:
                        return JsonResponse({'success': False, 'mensaje': 'Error al eliminar la imagen anterior'})

                # Guardar la nueva imagen con nombre personalizado
                archivo_nuevo.name = f"imagen_{imagen.id}.webp"
                imagen.direccion = archivo_nuevo

            imagen.save()
            return JsonResponse({'success': True, 'mensaje': 'Imagen modificado con éxito.'})
        else:
            return JsonResponse({'success': False, 'mensaje': 'No se pudo actualizar la imagen. Asegúrece de colocar valores válidos'})
    else:
        try:
            form = FormularioImagenExtra(instance=imagen)
            return render(request, 'modal_edicion.html', {
                'objeto':imagen,
                'form': form,
                'titulo': 'Editar Imagen'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de edición: {str(e)}'})
        
# Vista para eliminar una imagen
@login_required
def eliminar_imagen(request, id):
    try:
        imagen = get_object_or_404(ImagenExtra, id=id)
    except Exception as e:
        return JsonResponse({'success': False, 'mensaje': f'Error al buscar la imagen: {str(e)}'}, status=404)
    
    if request.method == 'POST':
        try:
            if imagen.direccion and os.path.isfile(imagen.direccion.path):
                os.remove(imagen.direccion.path)
            imagen.delete()
            return JsonResponse({'success': True, 'mensaje': 'Imagen eliminada con éxito.'})
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al eliminar la imagen del sistema: {str(e)}'})
    else:
        try:
            return render(request, 'modal_eliminacion.html', {
                'objeto': imagen,
                'form': FormularioImagenExtra(instance=imagen),
                'titulo': 'Eliminar imagen',
            })
        except Exception as e:
            return JsonResponse({'success': False, 'mensaje': f'Error al cargar el formulario de eliminación: {str(e)}'})
