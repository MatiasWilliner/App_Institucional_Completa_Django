import datetime
import io
import os
import shutil
import tempfile
import pytest
import json

from PIL import Image
from unittest.mock import patch

from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.contrib.auth.models import User

from AppCompletaEjemplo.factories import AreaFactory, CategoriaEventoFactory, CategoriaNoticiaFactory, EventoFactory, ImagenExtraFactory, NoticiaFactory, TallerFactory, crear_imagen_jpg, crear_pdf
from .models import Area, CategoriaEvento, CategoriaNoticia, Evento, ImagenExtra, Noticia, Taller




############################################## Tests panel de edicion de contenido #########################################


# Fixture con información para tests de navegación del panel de edición de contenido
@pytest.fixture
def info_vistas_panel_contenido():
    # Se devuelven los diccionarios con la información necesaria para los test parametrizados
    return [
        {
            "url": "app_gestion:menu_gestion_general",
            "titulo": 'Bienvenido al Administrador de contenido',
            "vista":"menu_gestion_general"
        },
        {
            "url": "app_gestion:menu_novedades",
            "titulo": 'Bienvenido a la sección "Novedades"',
            "vista":"menu_novedades"
        },
        {
            "url": "app_gestion:submenu_noticias",
            "titulo": 'Bienvenido a la subsección "Noticias"',
            "vista":"submenu_noticias"
        },
        {
            "url": "app_gestion:submenu_eventos",
            "titulo": 'Bienvenido a la subsección "Eventos"',
            "vista":"submenu_eventos"
        },
        {
            "url": "app_gestion:menu_nuestro_trabajo",
            "titulo": 'Bienvenido a la sección "Nuestro Trabajo"',
            "vista":"submenu_nuestro_trabajo"
        },
        {
            "url": "app_gestion:submenu_talleres",
            "titulo": 'Bienvenido a la subsección "Talleres"',
            "vista":"submenu_talleres"
        },
    ]     

# Test para probar las vistas del panel de gestión de contenido sin sesión iniciada
@pytest.mark.django_db
def test_vistas_panel_contenido_sin_sesion(client, info_vistas_panel_contenido, subtests):
    # Por cada diccionario que corresponde a un caso
    for opcion in info_vistas_panel_contenido:
        # Se toma cada caso como un subtest y se imprime de que caso se trata
        with subtests.test(vista=opcion["vista"]):
            # Realiza get a la ruta y guarda la respuesta en una variable para usar después
            response = client.get(reverse(opcion["url"]))
            # Comprueba que se obtenga el código esperado
            assert response.status_code == 302
            # Comprueba que se redireccione a la página correcta
            assert response.url == reverse("app_gestion:iniciar_sesion") 

# Test para probar las vistas del panel de gestión de contenido con sesión iniciada
@pytest.mark.django_db
def test_vistas_panel_contenido_con_sesion(client, info_vistas_panel_contenido, subtests):
    # Carga en la base de datos un usuario con los datos indicados
    User.objects.create_user(username="tester", password="12345")
    # Realiza un post a la ruta indicada y con los datos necesarios para el inicio de sesión
    client.post(reverse("app_gestion:iniciar_sesion"), {"username": "tester", "password": "12345"})
    for opcion in info_vistas_panel_contenido:
        with subtests.test(vista=opcion["vista"]):
            response = client.get(reverse(opcion["url"]))
            assert response.status_code == 200
            # Comprueba que el título se encuentre en la respuesta recibida
            assert opcion["titulo"] in response.text








############################################## Tests inicio y cierre de sesión #########################################


# Test para probar la carga de la página de inicio de sesión con exito
@pytest.mark.django_db
def test_iniciar_sesion_carga_formulario(client):
    response = client.get(reverse("app_gestion:iniciar_sesion"))
    assert response.status_code == 200
    # Comprueba que el texto indicado se encuentre en la respuesta obtenida
    assert "Administrador de contenido" in str(response.text)

# Test para probar el inicio de sesión exitoso
@pytest.mark.django_db
def test_iniciar_sesion_exitoso(client):
    User.objects.create_user(username="tester", password="12345")
    response = client.post(reverse("app_gestion:iniciar_sesion"), {"username": "tester", "password": "12345"})
    assert response.status_code == 302
    assert response.url == reverse("app_gestion:menu_gestion_general")
    response = client.get(reverse("app_gestion:menu_gestion_general"))
    # Comprueba que la sesión este iniciada
    assert response.wsgi_request.user.is_authenticated
    # Comrprueba que el usuario sea el correcto
    assert response.wsgi_request.user.username == "tester"

# Test para probar el inicio de sesión con datos inválidos
@pytest.mark.django_db
def test_iniciar_sesion_datos_invalidos(client):
    User.objects.create_user(username="tester", password="12345")
    response = client.post(reverse("app_gestion:iniciar_sesion"),
        {"username": "tester", "password": "123456"},
        follow=True
    )
    assert response.status_code == 200
    # Comprueba que la plantilla esperada este en las devueltas
    assert "iniciar_sesion.html" in [template.name for template in response.templates]
    # Obtiene la lista de mensajes y los guarda en una variable
    messages = list(get_messages(response.wsgi_request))
    # Comprueba que el mensaje esperado este entre los mensajes obtenidos
    assert any("El usuario o la contraseña son incorrectos." in str(message) for message in messages)

# Test para probar el inicio de sesión con campos vacíos
@pytest.mark.django_db
def test_iniciar_sesion_sin_datos(client):
    User.objects.create_user(username="tester", password="12345")
    response = client.post(reverse("app_gestion:iniciar_sesion"),
        {"username": "", "password": ""},
        follow=True
    )
    assert response.status_code == 200
    assert "iniciar_sesion.html" in [template.name for template in response.templates]
    messages = list(get_messages(response.wsgi_request))
    assert any("El usuario o la contraseña son incorrectos." in str(message) for message in messages)

# Test para probar el inicio de sesión con excepción
@pytest.mark.django_db
def test_iniciar_sesion_excepcion(client):
    User.objects.create_user(username="tester", password="12345")
    # Crea un mock para el formulario de autenticación usado en la vista y lanza una excepción cada vez que 
    # se intente crear una instancia de dicho formulario. Luego realiza el post que se va a ver afectado por 
    # la excepción
    with patch("app_gestion.views.AuthenticationForm", side_effect=Exception()):
        response = client.post(reverse("app_gestion:iniciar_sesion"), {"username": "tester", "password": "12345"}, follow=True)
    assert "iniciar_sesion.html" in [template.name for template in response.templates]
    assert response.status_code == 200
    messages = list(get_messages(response.wsgi_request))
    assert any("Ocurrió un error inesperado" in str(message) for message in messages)

# Test para probar el cierre de sesión exitoso
@pytest.mark.django_db
def test_cerrar_sesion(client):
    User.objects.create_user(username="tester", password="12345")
    response = client.post(reverse("app_gestion:iniciar_sesion"), {"username": "tester", "password": "12345"})
    response = client.post(reverse("app_gestion:cerrar_sesion"))
    assert response.status_code == 302
    assert response.url == reverse("app_gestion:iniciar_sesion") 
    response = client.get(reverse("app_gestion:menu_gestion_general"))
    assert not response.wsgi_request.user.is_authenticated








############################################## Tests para CRUDs con archivo #########################################


# Fixture que se ejecuta automaticamente para limpiar MEDIA_ROOT entre los test
@pytest.fixture(autouse=True, scope="function")
def limpiar_media(settings):
    # Crea un directorio temporal para MEDIA_ROOT
    tmp_media = tempfile.mkdtemp()
    # Reemplaza el media con el directorio temporal
    settings.MEDIA_ROOT = tmp_media
    # Lugar donde se ejecuta el test
    yield  
    # Limpia después del test
    shutil.rmtree(tmp_media)

# Fixture con información para test parametrizados sobre CRUDs con archivos
@pytest.fixture()
def modelos_cruds_con_archivo():
    categoria_noticias = CategoriaNoticiaFactory.create()
    categoria_eventos = CategoriaEventoFactory.create()
    evento = EventoFactory.build(categoria=categoria_eventos)
    noticia = NoticiaFactory.build(categoria=categoria_noticias)
    area=AreaFactory.build()
    taller=TallerFactory.build()
    imagen_extra=ImagenExtraFactory.build(taller=taller)
    imagen_edicion_noticia = crear_imagen_jpg("imagen_noticia_edicion.jpg")
    imagen_edicion_evento = crear_imagen_jpg("imagen__evento_edicion.jpg")
    imagen_edicion_area = crear_imagen_jpg("imagen__area_edicion.jpg")
    imagen_edicion_taller = crear_imagen_jpg("imagen__taller_edicion.jpg")
    imagen_edicion_imagen_extra = crear_imagen_jpg("imagen__extra_edicion.jpg")
    User.objects.create_user(username="tester", password="12345")
    return [
        {
            "modelo": Noticia,
            "url_creacion": "app_gestion:crear_noticia",
            "url_listado": "app_gestion:listado_noticias",
            "url_listado_ajax": "app_gestion:listado_noticias_ajax",
            "url_edicion": "app_gestion:editar_noticia",
            "url_eliminacion": "app_gestion:eliminar_noticia",
            "datos_ejemplo": {"titulo":noticia.titulo,"descripcion": noticia.descripcion,"categoria":noticia.categoria.id,"fecha":noticia.fecha,"imagen":noticia.imagen},
            "datos_ejemplo_modificados": {"titulo":"Noticia modificada","descripcion": noticia.descripcion,"categoria":noticia.categoria.id,"fecha":noticia.fecha,"imagen":imagen_edicion_noticia},
            "campo_comparar": "titulo",
            "formulario":"app_gestion.views.FormularioNoticia",
            "nombre_imagen":"noticia_",
            "caso":"noticia",
            "caso_plural":"noticias",
            "factory":NoticiaFactory
        },
        {
            "modelo": Evento,
            "url_creacion": "app_gestion:crear_evento",
            "url_listado": "app_gestion:listado_eventos",
            "url_listado_ajax": "app_gestion:listado_eventos_ajax",
            "url_edicion": "app_gestion:editar_evento",
            "url_eliminacion": "app_gestion:eliminar_evento",
            "datos_ejemplo": {"titulo":evento.titulo,"descripcion": evento.descripcion,"formulario":evento.formulario,"categoria":evento.categoria.id,"fecha":evento.fecha,"hora":evento.hora,"modalidad":evento.modalidad,"lugar":evento.lugar,"imagen":evento.imagen},
            "datos_ejemplo_modificados": {"titulo":"Evento modificado","descripcion": evento.descripcion,"formulario":evento.formulario,"categoria":evento.categoria.id,"fecha":evento.fecha,"hora":evento.hora,"modalidad":evento.modalidad,"lugar":evento.lugar,"imagen":imagen_edicion_evento},
            "campo_comparar": "titulo",
            "formulario":"app_gestion.views.FormularioEvento",
            "nombre_imagen":"evento_",
            "caso":"evento",
            "caso_plural":"eventos",
            "factory":EventoFactory
        },
        {
            "modelo": Area,
            "url_creacion": "app_gestion:crear_area",
            "url_listado": "app_gestion:listado_areas",
            "url_listado_ajax": "app_gestion:listado_areas_ajax",
            "url_edicion": "app_gestion:editar_area",
            "url_eliminacion": "app_gestion:eliminar_area",
            "datos_ejemplo": {"nombre":area.nombre,"descripcion": area.descripcion,"imagen":area.imagen},
            "datos_ejemplo_modificados": {"nombre":"Área modificada","descripcion": area.descripcion,"imagen":imagen_edicion_area},
            "campo_comparar": "nombre",
            "formulario":"app_gestion.views.FormularioArea",
            "nombre_imagen":"area_",
            "caso":"area",
            "caso_plural":"areas",
            "factory":AreaFactory
        },
        {
            "modelo": Taller,
            "url_creacion": "app_gestion:crear_taller",
            "url_listado": "app_gestion:listado_talleres",
            "url_listado_ajax": "app_gestion:listado_talleres_ajax",
            "url_edicion": "app_gestion:editar_taller",
            "url_eliminacion": "app_gestion:eliminar_taller",
            "datos_ejemplo": {"titulo":taller.titulo,"descripcion": taller.descripcion,"formulario":taller.formulario,"imagen":taller.imagen},
            "datos_ejemplo_modificados": {"titulo":"Taller modificado","descripcion": taller.descripcion,"formulario":taller.formulario,"imagen":imagen_edicion_taller},
            "campo_comparar": "titulo",
            "formulario":"app_gestion.views.FormularioTaller",
            "nombre_imagen":"taller_",
            "caso":"taller",
            "caso_plural":"talleres",
            "factory":TallerFactory
        },
        {
            "modelo": ImagenExtra,
            "url_creacion": "app_gestion:crear_imagen",
            "url_listado": "app_gestion:listado_imagenes",
            "url_listado_ajax": "app_gestion:listado_imagenes_ajax",
            "url_edicion": "app_gestion:editar_imagen",
            "url_eliminacion": "app_gestion:eliminar_imagen",
            "datos_ejemplo": {"titulo":imagen_extra.titulo, "direccion":imagen_extra.direccion},
            "datos_ejemplo_modificados": {"titulo":"Imagen modificada", "direccion":imagen_edicion_imagen_extra},
            "campo_comparar": "titulo",
            "formulario":"app_gestion.views.FormularioImagenExtra",
            "nombre_imagen":"imagen_",
            "caso":"imagen",
            "caso_plural":"imagenes",
            "factory":ImagenExtraFactory
        },
    ]    


## Tests de carga de datos. Casos con archivo ##

# Test para probar la creación exitosa en crud con archivo
@pytest.mark.django_db
def test_cear_exito_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="crear_" + opcion["caso"]):
            # Realiza el post con la url, los datos de ejemplo y la indicación de que se pasan archivos
            response = client.post(reverse(opcion["url_creacion"]), opcion["datos_ejemplo"],format="multipart")
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is True
            assert "éxito" in json_data['mensaje']
    
# Test para probar la carga con datos invalidos en crud con archivo
@pytest.mark.django_db
def test_crear_datos_invalidos_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="crear_" + opcion["caso"]):
            response = client.post(reverse(opcion["url_creacion"]), {},format="multipart")
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "No se pudo" in json_data['mensaje']

# Test para probar el camino de excepción en la creación en crud con archivo
@pytest.mark.django_db
def test_crear_excepcion_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="crear_" + opcion["caso"]):
            categoria = CategoriaNoticiaFactory.create()
            instance = NoticiaFactory.build(categoria=categoria)
            datos = {
                "titulo": instance.titulo,
                "descripcion": instance.descripcion,
                "categoria": instance.categoria.id,
                "fecha": instance.fecha,
                "imagen": instance.imagen,
            }
            with patch(opcion["formulario"]) as MockForm:
                instance = MockForm.return_value
                instance.save.side_effect = Exception()
                response = client.post(reverse(opcion["url_creacion"]), datos, format="multipart")
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error" in json_data['mensaje']

# Test para probar la carga del modal de creación en crud con archivo
@pytest.mark.django_db
def test_crear_cargar_modal_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="crear_" + opcion["caso"]):
            response = client.get(reverse(opcion["url_creacion"]))
            assert response.status_code == 200
            content = response.content.decode()
            assert "Cargar" in content
            assert "<form" in content

# Test para probar la carga del modal de creación al ocurrir un error en la misma en crud con archivo
@pytest.mark.django_db
def test_crear_error_cargar_modal_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="crear_" + opcion["caso"]):
            with patch(opcion["formulario"], side_effect=Exception("Error instanciando formulario")):
                response = client.get(reverse(opcion["url_creacion"]))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["success"] is False
            assert "Error al cargar el formulario de creación:" in json_data["mensaje"]


## Tests de edición de datos. Casos con archivo ##

# Test para probar la edición exitosa en crud con archivo
@pytest.mark.django_db
def test_editar_exito_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="editar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            response = client.post(reverse(opcion["url_edicion"], args=[instance.id]),opcion.get("datos_ejemplo_modificados"),format="multipart")
            assert response.status_code == 200
            instance.refresh_from_db()
            for field, valor in opcion.get("datos_ejemplo_modificados").items():
                attr = getattr(instance, field)
                if hasattr(attr, "id"):
                    assert attr.id == valor
                elif isinstance(attr, datetime.time):
                    # Compara la hora con la esperada comprobando antes el formato de la hora para ver si se debe corregir
                    assert attr == (
                        valor if isinstance(valor, datetime.time) 
                        else datetime.time.fromisoformat(valor)
                    )
                elif field == "imagen":
                    # Comprueba que termine como se espera si es imagen
                    assert instance.imagen.name.endswith(f"{opcion['nombre_imagen']}{instance.id}.webp")
                elif field == "direccion":
                    # Comprueba que termine como se espera si es imagen extra
                    assert instance.direccion.name.endswith(f"{opcion['nombre_imagen']}{instance.id}.webp")
                elif field == "formulario":
                    # Comprueba el inicio de la url del formulario
                    assert attr.startswith(valor)
                else:
                    assert attr == valor
    
# Test para probar la edición cuando no se encuentra el objeto a editar en crud con archivo
@pytest.mark.django_db
def test_editar_objeto_inexistente_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="editar_" + opcion["caso"]):
            response = client.post(reverse(opcion["url_edicion"], args=[5]))
            assert response.status_code == 404
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al buscar" in json_data['mensaje']

# Test para probar la edición cuando ocurre un error en el guardado por usar otro tipo de archivo en crud con archivo
@pytest.mark.django_db
def test_editar_error_archivo_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="editar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            # Copia el diccionario con los datos modificados
            datos_invalidos = opcion["datos_ejemplo_modificados"].copy()
            if "imagen" in datos_invalidos:
                datos_invalidos["imagen"] = crear_pdf("documento.pdf")
            else:
                datos_invalidos["direccion"] = crear_pdf("documento.pdf")
            response = client.post(reverse(opcion["url_edicion"], args=[instance.id]), datos_invalidos,format="multipart")
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "No se pudo actualizar" in json_data['mensaje']

# Test para probar la edición cuando ocurre un error en el guardado en crud con archivo
@pytest.mark.django_db
def test_editar_exito_sin_imagen_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="editar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            datos_invalidos = opcion["datos_ejemplo_modificados"].copy()
            if hasattr(opcion["modelo"],"imagen"):
                datos_invalidos.pop("imagen", None)
            elif hasattr(opcion["modelo"],"direccion"):
                datos_invalidos.pop("direccion", None)
            response = client.post(reverse(opcion["url_edicion"], args=[instance.id]), datos_invalidos, format="multipart")
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is True
            assert "éxito" in json_data['mensaje']
            instance.refresh_from_db()
            for field, valor in opcion.get("datos_ejemplo_modificados").items():
                attr = getattr(instance, field)
                if hasattr(attr, "id"):
                    assert attr.id == valor
                elif isinstance(attr, datetime.time):
                    assert attr == (valor if isinstance(valor, datetime.time) else datetime.time.fromisoformat(valor))
                elif field == "imagen":
                    assert instance.imagen.name.endswith(f"{opcion['nombre_imagen']}1.webp")
                elif field == "direccion":
                    assert instance.direccion.name.endswith(f"{opcion['nombre_imagen']}1.webp")
                else:
                    assert attr == valor

# Test para probar la edición cuando ocurre un error en el guardado de la imagen en crud con archivo
@pytest.mark.django_db
def test_editar_error_guardado_imagen_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="editar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            with patch("app_gestion.views.os.remove", side_effect=Exception("Error al borrar archivo")):
                response = client.post(reverse(opcion["url_edicion"], args=[instance.id]),opcion.get("datos_ejemplo_modificados"),format="multipart")
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al eliminar" in json_data['mensaje']

# Test para probar la edición en la carga del modal en crud con archivo
@pytest.mark.django_db
def test_editar_cargar_modal_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="editar_" + opcion["caso"]): 
            instance = opcion["factory"].create()
            response = client.get(reverse(opcion["url_edicion"],args=[instance.id]))
            assert response.status_code == 200
            content = response.content.decode()
            assert "Editar" in content
            assert "<form" in content

# Test para probar la edición al ocurrir un problema en la carga del modal en crud con archivo
@pytest.mark.django_db
def test_editar_error_cargar_modal_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="editar_" + opcion["caso"]):        
            instance = opcion["factory"].create()
            with patch(opcion["formulario"], side_effect=Exception("Error instanciando formulario")):
                response = client.get(reverse(opcion["url_edicion"], args=[instance.id]))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["success"] is False
            assert "Error al cargar el formulario de edición:" in json_data["mensaje"]


## Tests de eliminación de datos. Casos con archivo ##

# Test para probar la eliminación exitosa en crud con archivo
@pytest.mark.django_db
def test_eliminar_exito_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            # Obtiene el path absoluto en MEDIA_ROOT
            if hasattr(instance,"imagen"):
                ruta = instance.imagen.path
            else:
                ruta = instance.direccion.path
            response = client.post(reverse(opcion["url_eliminacion"], args=[instance.id]))
            assert response.status_code == 200
            assert not opcion["modelo"].objects.filter(id=instance.id).exists()
            # Verifica que no exista en disco la ruta del archivo
            assert not os.path.exists(ruta)

# Test para probar la eliminación de un elemento inválido en crud con archivo
@pytest.mark.django_db
def test_eliminar_objeto_inexistente_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            response = client.post(reverse(opcion["url_eliminacion"], args=[5]))
            assert response.status_code == 404
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al buscar" in json_data['mensaje']

# Test para probar la eliminación cuando el formulario no es válido en crud con archivo
@pytest.mark.django_db
def test_eliminar_formulario_no_valido_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            # Mockea el método delete del modelo porque en el modal de eliminación no hay formulario
            with patch(f"{opcion['modelo'].__module__}.{opcion['modelo'].__name__}.delete", side_effect=Exception()):
                response = client.post(reverse(opcion["url_eliminacion"], args=[instance.id]))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al eliminar" in json_data['mensaje']

# Test para probar la eliminación en la carga del modal en crud con archivo
@pytest.mark.django_db
def test_eliminar_cargar_modal_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            response = client.get(reverse(opcion["url_eliminacion"],args=[instance.id]))
            assert response.status_code == 200
            content = response.content.decode()
            assert "Eliminar" in content
            assert "<form" not in content

# Test para probar la eliminación al ocurrir un problema en la carga del modal en crud con archivo
@pytest.mark.django_db
def test_eliminar_error_cargar_modal_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            with patch("app_gestion.views.render", side_effect=Exception("Error al abrir modal")):
                response = client.get(reverse(opcion["url_eliminacion"], args=[instance.id]))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al cargar el formulario de eliminación:" in json_data['mensaje']


## Tests de lectura de datos. Casos con archivo ##

# Test para lectura sin ajax en crud con archivo
@pytest.mark.django_db
def test_lectura_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="visualizar_listado_" + opcion["caso_plural"]):
            response = client.get(reverse(opcion["url_listado"]))
            assert response.status_code == 200

# Test para lectura con ajax en crud con archivo
@pytest.mark.django_db
def test_lectura_ajax_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(vista="visualizar_listado_" + opcion["caso_plural"] + "_ajax"):
            instance = opcion["factory"].create()
            response = client.get(reverse(opcion["url_listado_ajax"]),HTTP_X_REQUESTED_WITH="XMLHttpRequest")
            assert response.status_code == 200
            data = json.loads(response.content)
            rows = data
            field = opcion.get("campo_comparar")
            valor_esperado = getattr(instance, field)
            assert valor_esperado in [row[field] for row in rows]

            imagen = opcion["datos_ejemplo"].get("imagen")
            if imagen and hasattr(imagen, "name"):
                try:
                    if os.path.exists(imagen.name):
                        os.remove(imagen.name)
                except Exception as e:
                    print(f"No se pudo eliminar la imagen {imagen.name}: {e}")


## Test para comprobar el funcionamiento continuo. Casos con archivo ##

# Test para funcionamiento completo en crud con archivo
@pytest.mark.django_db
def test_completo_avanzado(client, modelos_cruds_con_archivo, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_con_archivo:
        with subtests.test(caso=opcion["caso"]):
            
            # Creación
            response = client.post(reverse(opcion["url_creacion"]), opcion["datos_ejemplo"],format="multipart")
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is True
            assert "éxito" in json_data['mensaje']

            # Edición
            if hasattr(opcion["modelo"], "nombre"):
                instance = opcion["modelo"].objects.get(nombre=opcion["datos_ejemplo"][opcion["campo_comparar"]])
            else:
                instance = opcion["modelo"].objects.get(titulo=opcion["datos_ejemplo"][opcion["campo_comparar"]])
            response = client.post(reverse(opcion["url_edicion"], args=[instance.id]),opcion.get("datos_ejemplo_modificados"),format="multipart")
            assert response.status_code == 200
            instance.refresh_from_db()
            for field, valor in opcion.get("datos_ejemplo_modificados").items():
                attr = getattr(instance, field)
                if hasattr(attr, "id"):  # si es FK
                    assert attr.id == valor
                elif isinstance(attr, datetime.time):  # hora
                    assert attr == (
                        valor if isinstance(valor, datetime.time) 
                        else datetime.time.fromisoformat(valor)
                    )
                elif field == "imagen":
                    assert instance.imagen.name.endswith(f"{opcion['nombre_imagen']}{instance.id}.webp")
                elif field == "direccion":
                    assert instance.direccion.name.endswith(f"{opcion['nombre_imagen']}{instance.id}.webp")
                elif field == "formulario":
                    # URL normalizada: usar startswith en lugar de igualdad exacta
                    assert attr.startswith(valor)
                else:
                    assert attr == valor

            # Visualización sin ajax
            response = client.get(reverse(opcion["url_listado"]))
            assert response.status_code == 200

            # Visualización con ajax
            response = client.get(reverse(opcion["url_listado_ajax"]),HTTP_X_REQUESTED_WITH="XMLHttpRequest")
            assert response.status_code == 200
            data = json.loads(response.content)
            rows = data
            field = opcion.get("campo_comparar")
            valor_esperado = getattr(instance, field)
            assert valor_esperado in [row[field] for row in rows]

            # Eliminación
            if hasattr(instance,"imagen"):
                ruta = instance.imagen.path
            else:
                ruta = instance.direccion.path
            response = client.post(reverse(opcion["url_eliminacion"], args=[instance.id]))
            assert response.status_code == 200
            assert not opcion["modelo"].objects.filter(id=instance.id).exists()
            assert not os.path.exists(ruta)








############################################## Tests para CRUDs básicos #########################################


# Fixture con información para test parametrizados sobre CRUDs básicos
@pytest.fixture
def modelos_cruds_basicos():
    # Se cargan en la base de datos los objetos a utilizar
    User.objects.create_user(username="tester", password="12345")
    # Se arman los objetos a utilizar sin guardarlos en la base de datos
    categoria_eventos = CategoriaEventoFactory.build()
    categoria_noticias = CategoriaNoticiaFactory.build()
    return [
        {
            "modelo": CategoriaNoticia,
            "url_creacion": "app_gestion:crear_categoria_noticia",
            "url_listado": "app_gestion:listado_categorias_noticias",
            "url_listado_ajax": "app_gestion:listado_categorias_noticias_ajax",
            "url_edicion": "app_gestion:editar_categoria_noticia",
            "url_eliminacion": "app_gestion:eliminar_categoria_noticia",
            "datos_ejemplo":  {"descripcion": categoria_noticias.descripcion, "color":categoria_noticias.color},
            "datos_ejemplo_modificados": {"descripcion": "Categoria modificada", "color":categoria_noticias.color},
            "campo_comparar": "descripcion",
            "formulario":"app_gestion.views.FormularioCategoriaNoticia",
            "vista":"crear_categoria_evento",
            "caso":"categoria_noticia",
            "caso_plural":"categorias_noticias",
            "factory":CategoriaNoticiaFactory
        },
        {
            "modelo": CategoriaEvento,
            "url_creacion": "app_gestion:crear_categoria_evento",
            "url_listado": "app_gestion:listado_categorias_eventos",
            "url_listado_ajax": "app_gestion:listado_categorias_eventos_ajax",
            "url_edicion": "app_gestion:editar_categoria_evento",
            "url_eliminacion": "app_gestion:eliminar_categoria_evento",
            "datos_ejemplo":  {"descripcion": categoria_eventos.descripcion, "color":categoria_eventos.color},
            "datos_ejemplo_modificados": {"descripcion": "Categoria modificada", "color":categoria_eventos.color},
            "campo_comparar": "descripcion",
            "formulario":"app_gestion.views.FormularioCategoriaEvento",
            "caso":"categoria_evento",
            "caso_plural":"categorias_eventos",
            "factory":CategoriaEventoFactory
        },
    ]     


## Tests de carga de datos. Casos básicos (sin imágen, archivo, etc) ##

# Test para probar la creación exitosa
@pytest.mark.django_db
def test_cear_exito_basico(client, modelos_cruds_basicos, subtests):
    # Incia sesión con los datos del usuario cargado en la base de datos en el fixture
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="crear_" + opcion["caso"]):
            # Realiza un post con la ruta y los datos para realizar la carga
            response = client.post(reverse(opcion["url_creacion"]), opcion["datos_ejemplo"])
            assert response.status_code == 200
            # Convierte la respuesta json a un objeto de python y lo guarda en una variable
            json_data = response.json()
            # Comprueba que 'success' se True en la respuesta obtenida
            assert json_data['success'] is True
            # Comprueba que la palabra indicada se enceuntre en el mensaje de la respuesta obtenida
            assert "éxito" in json_data['mensaje']

# Test para probar la carga con datos invalidos
@pytest.mark.django_db
def test_crear_datos_invalidos_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="crear_" + opcion["caso"]):
            response = client.post(reverse(opcion["url_creacion"]), {})
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "No se pudo cargar" in json_data['mensaje']

# Test para probar el camino de excepción en la creación
@pytest.mark.django_db
def test_crear_excepcion_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="crear_" + opcion["caso"]):
            # Mockea el formulario usado
            with patch(opcion["formulario"]) as MockForm:
                # Guarda una instancia falsa del formulario mockeado
                instance = MockForm.return_value
                # Lanza una excepción al intentar el guardado del formulario
                instance.save.side_effect = Exception()
                response = client.post(reverse(opcion["url_creacion"]), opcion["datos_ejemplo"])
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error" in json_data['mensaje']

# Test para probar la carga del modal de creación
@pytest.mark.django_db
def test_crear_cargar_modal_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="crear_" + opcion["caso"]):
            response = client.get(reverse(opcion["url_creacion"]))
            assert response.status_code == 200
            # Convierte a un string Unicode usando la codificación utf-8
            content = response.content.decode()
            # Comprueba que lo indicado se obtenga en la respuesta
            assert "Cargar" in content
            assert "<form" in content

# Test para probar la carga del modal de creación al ocurrir un error en la misma
@pytest.mark.django_db
def test_crear_error_cargar_modal_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="crear_" + opcion["caso"]):
            with patch(opcion["formulario"], side_effect=Exception("Error instanciando formulario")):
                response = client.get(reverse(opcion["url_creacion"]))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["success"] is False
            assert "Error al cargar el formulario de creación:" in json_data["mensaje"]


## Tests de edición de datos ##

# Test para probar la edición exitosa
@pytest.mark.django_db
def test_editar_exito_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="editar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            # Realiza un post con la url, el argumento necesario y los datos nuevos para el formulario
            response = client.post(reverse(opcion["url_edicion"], args=[instance.id]),opcion.get("datos_ejemplo_modificados"))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is True
            assert "éxito" in json_data['mensaje']
            # Actualiza la instancia con la información de la base de datos
            instance.refresh_from_db()
            # Por cada campo-valor obtenidos en los datos de ejemplo actualizados
            for field, valor in opcion.get("datos_ejemplo_modificados").items():
                # Obtiene el valor del atributo indicado de instance
                attr = getattr(instance, field)
                # Si el atributo es id
                if hasattr(attr, "id"):
                    # Comprueba que el id coincida
                    assert attr.id == valor
                else:
                    # Comprueba que el atributo coincida
                    assert attr == valor

# Test para probar la edición cuando no se encuentra el objeto a editar
@pytest.mark.django_db
def test_editar_objeto_inexistente_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="editar_" + opcion["caso"]):
            response = client.post(reverse(opcion["url_edicion"], args=[5]))
            assert response.status_code == 404
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al buscar" in json_data['mensaje']

# Test para probar la edición cuando ocurre un error en el guardado
@pytest.mark.django_db
def test_editar_error_guardado_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="editar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            datos_invalidos = opcion["datos_ejemplo_modificados"].copy()
            datos_invalidos["campo_comparar"] = ""
            with patch(opcion["formulario"]) as MockForm:
                mock_form = MockForm.return_value
                mock_form.is_valid.return_value = False
                response = client.post(reverse(opcion["url_edicion"], args=[instance.id]), datos_invalidos)
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "No se pudo actualizar" in json_data['mensaje']

# Test para probar la edición en la carga del modal
@pytest.mark.django_db
def test_editar_cargar_modal_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="editar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            response = client.get(reverse(opcion["url_edicion"],args=[instance.id]))
            assert response.status_code == 200
            content = response.content.decode()
            assert "Editar" in content
            assert "<form" in content

# Test para probar la edición al ocurrir un problema en la carga del modal
@pytest.mark.django_db
def test_editar_error_cargar_modal_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="editar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            with patch(opcion["formulario"], side_effect=Exception("Error instanciando formulario")):
                response = client.get(reverse(opcion["url_edicion"], args=[instance.id]))
            assert response.status_code == 200 
            json_data = response.json()
            assert json_data["success"] is False
            assert "Error al cargar el formulario de edición:" in json_data["mensaje"]


## Tests de eliminación de datos ##

# Test para probar la eliminación exitosa
@pytest.mark.django_db
def test_eliminar_exito_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            response = client.post(reverse(opcion["url_eliminacion"], args=[instance.id]))
            assert response.status_code == 200
            # Comprueba que no se encuentre el objeto borrado
            assert not opcion["modelo"].objects.filter(id=instance.id).exists()
            json_data = response.json()
            assert json_data["success"] is True
            assert "éxito" in json_data["mensaje"]
            
# Test para probar la eliminación cuando no se encuentra el objeto
@pytest.mark.django_db
def test_eliminar_objeto_inexistente_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            response = client.post(reverse(opcion["url_eliminacion"], args=[5]))
            assert response.status_code == 404
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al buscar" in json_data['mensaje']

# Test para probar la eliminación cuando el formulario no es válido
@pytest.mark.django_db
def test_eliminar_formulario_no_valido_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            with patch(f"{opcion['modelo'].__module__}.{opcion['modelo'].__name__}.delete", side_effect=Exception()):
                response = client.post(reverse(opcion["url_eliminacion"], args=[instance.id]))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al eliminar" in json_data['mensaje']

# Test para probar la eliminación en la carga del modal
@pytest.mark.django_db
def test_eliminar_cargar_modal_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            response = client.get(reverse(opcion["url_eliminacion"],args=[instance.id]))
            assert response.status_code == 200
            content = response.content.decode()
            assert "Eliminar" in content
            assert "<form" not in content

# Test para probar la eliminación al ocurrir un problema en la carga del modal
@pytest.mark.django_db
def test_eliminar_error_cargar_modal_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="eliminar_" + opcion["caso"]):
            instance = opcion["factory"].create()
            with patch("app_gestion.views.render", side_effect=Exception("Error al abrir modal")):
                response = client.get(reverse(opcion["url_eliminacion"], args=[instance.id]))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is False
            assert "Error al cargar el formulario de eliminación:" in json_data['mensaje']


## Tests de lectura de datos ##

# Test para lectura sin ajax
@pytest.mark.django_db
def test_lectura(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="visualizar_listado_" + opcion["caso_plural"]):
            response = client.get(reverse(opcion["url_listado"]))
            assert response.status_code == 200

# Test para lectura con ajax
@pytest.mark.django_db
def test_lectura_ajax(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(vista="visualizar_listado_" + opcion["caso_plural"] + "_ajax"):
            instance = opcion["factory"].create()
            # Realiza el get con la url y el encabezado necesario para indicar que es una petición AJAX
            response = client.get(reverse(opcion["url_listado_ajax"]), HTTP_X_REQUESTED_WITH="XMLHttpRequest")
            assert response.status_code == 200
            # Transforma la respuesta en JSON a un objeto python
            data = json.loads(response.content)
            rows = data
            field = opcion.get("campo_comparar")
            valor_esperado = getattr(instance, field)
            # Comprueba que el valor esperado coincida con alguno de los devultos en la respuesta
            assert valor_esperado in [row[field] for row in rows]


## Test para comprobar el funcionamiento continuo ##

# Test para funcionamiento completo
@pytest.mark.django_db
def test_completo_basico(client, modelos_cruds_basicos, subtests):
    client.login(username="tester", password="12345")
    for opcion in modelos_cruds_basicos:
        with subtests.test(caso=opcion["caso"]):

            # Creación
            response = client.post(reverse(opcion["url_creacion"]), opcion["datos_ejemplo"])
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is True
            assert "éxito" in json_data['mensaje']

            # Edición
            instance = opcion["modelo"].objects.get(**opcion["datos_ejemplo"])
            response = client.post(reverse(opcion["url_edicion"], args=[instance.id]),opcion.get("datos_ejemplo_modificados"))
            assert response.status_code == 200
            json_data = response.json()
            assert json_data['success'] is True
            assert "éxito" in json_data['mensaje']
            instance.refresh_from_db()
            for field, valor in opcion.get("datos_ejemplo_modificados").items():
                attr = getattr(instance, field)
                if hasattr(attr, "id"):
                    assert attr.id == valor
                else:
                    assert attr == valor

            # Visualización sin ajax
            response = client.get(reverse(opcion["url_listado"]))
            assert response.status_code == 200

            # Visualización con ajax
            response = client.get(reverse(opcion["url_listado_ajax"]), HTTP_X_REQUESTED_WITH="XMLHttpRequest")
            assert response.status_code == 200
            data = json.loads(response.content)
            rows = data
            field = opcion.get("campo_comparar")
            valor_esperado = getattr(instance, field)
            assert valor_esperado in [row[field] for row in rows]

            # Eliminación
            response = client.post(reverse(opcion["url_eliminacion"], args=[instance.id]))
            assert response.status_code == 200
            assert not opcion["modelo"].objects.filter(id=instance.id).exists()
            json_data = response.json()
            assert json_data["success"] is True
            assert "éxito" in json_data["mensaje"]
