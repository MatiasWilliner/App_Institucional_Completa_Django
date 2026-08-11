import os
import pytest
import datetime

from django.contrib.messages import get_messages
from django.urls import reverse
from unittest.mock import patch

from AppCompletaEjemplo.factories import AreaFactory, ImagenExtraFactory, NoticiaFactory, EventoFactory, CategoriaNoticiaFactory, CategoriaEventoFactory, TallerFactory
from app_gestion.models import CategoriaNoticia, Noticia, CategoriaEvento, Evento, Area, Taller, ImagenExtra


############################################## Tests sección "Home" #########################################


# Test para probar la página home sin información para la misma
@pytest.mark.django_db
def test_pagina_home_sin_info(client):
    # Realiza get a la ruta y guarda la respuesta en una variable para usar después
    response = client.get(reverse("app_principal:home"))
    # Comprueba que se obtenga el código esperado
    assert response.status_code == 200
    # Comprueba que se obtenga la plantilla esperada
    assert "home.html" in [template.name for template in response.templates]
    # Comprueba que no había datos cargados en la base de datos
    assert Noticia.objects.count()==0
    assert Evento.objects.count()==0
    # Comprueba que se obtengan listas vacías
    assert list(response.context["noticias"]) == []
    assert list(response.context["eventos"]) == []

# Test para probar la página home con información para la misma
@pytest.mark.django_db
def test_pagina_home_con_info(client):
    # Carga de datos en la base de datos
    noticia=NoticiaFactory.create()
    evento=EventoFactory.create()
    # Realiza get a la ruta 
    response = client.get(reverse("app_principal:home"))
    # Comprueba que se obtenga el código esperado
    assert response.status_code == 200
    # Comprueba que se obtenga la plantilla esperada
    assert "home.html" in [t.name for t in response.templates]
    # Comprueba que no había datos cargados en la base de datos
    assert Noticia.objects.count()==1
    assert Evento.objects.count()==1
    # Comprueba que se obtengan listas correctas
    assert list(response.context["noticias"])
    assert list(response.context["eventos"])

    # Elimina la imagen de la noticia que se cargó en media y se usó para el test
    if noticia and hasattr(noticia, "imagen") and noticia.imagen:
        ruta = noticia.imagen.path
        if os.path.exists(ruta):
            try:
                os.remove(ruta)
            except Exception as e:
                print(f"No se pudo eliminar el archivo {ruta}: {e}")
    # Elimina la imagen del evento que se cargó en media y se usó para el test
    if evento and hasattr(evento, "imagen") and evento.imagen:
        ruta = evento.imagen.path
        if os.path.exists(ruta):
            try:
                os.remove(ruta)
            except Exception as e:
                print(f"No se pudo eliminar el archivo {ruta}: {e}")









############################################## Tests sección "Sobre Nosotros" #########################################


# Test para probar la página sobre nosotros
@pytest.mark.django_db
def test_pagina_sobre_nosotros(client):
    response = client.get(reverse("app_principal:sobre_nosotros"))
    assert response.status_code == 200
    assert "sobre_nosotros.html" in [template.name for template in response.templates] 








############################################## Tests sección "Contacto" #########################################


# Test para probar la página contacto
@pytest.mark.django_db
def test_pagina_contacto(client):
    response = client.get(reverse("app_principal:contacto"))
    assert response.status_code == 200
    content = response.content.decode()
    assert '<form' in content
    assert "contacto.html" in [template.name for template in response.templates] 

# Test para probar el correcto envío de mail
@pytest.mark.django_db
def test_exito_envio_mail(client):
    with patch("app_principal.views.requests.post") as mock_recaptcha, \
         patch("app_principal.views.EmailMultiAlternatives.send") as mock_send:
        # Simula captcha válido
        mock_recaptcha.return_value.json.return_value = {"success": True}
        # Simula envío exitoso de mail
        mock_send.return_value = 1
        response = client.post(reverse("app_principal:enviar_mail_personalizado"),
            {"g-recaptcha-response": "fake-token","nombre_completo": "Nombre Apellido", "email":"email@hotmail.com", "telefono":"345678", "consulta":"Esta es una consulta de prueba"},
            follow=True
        )
    assert response.status_code == 200
    assert response.request["PATH_INFO"] == reverse("app_principal:contacto")
    messages = list(get_messages(response.wsgi_request))
    assert any("Correo enviado correctamente." in str(message) for message in messages)

# Test para probar el error en envio de mail por respuesta negativa en la validación de recaptcha
@pytest.mark.django_db
def test_error_usuario_validacion_envio_mail(client):
    with patch("app_principal.views.requests.post") as mock_recaptcha:
        mock_recaptcha.return_value.json.return_value = {"success": False}
        response = client.post(reverse("app_principal:enviar_mail_personalizado"),
            {"g-recaptcha-response": "fake-token","nombre_completo": "Nombre Apellido", "email":"email@hotmail.com", "telefono":"345678", "consulta":"Esta es una consulta de prueba"},
            follow=True
        )
    messages = list(get_messages(response.wsgi_request))
    assert any("Ocurrió un inconveniente al verificar la seguridad. Intentá nuevamente más tarde." in str(message) for message in messages)

# Test para probar el error en envio de mail por ocurrencia de error en proceso de validación de recaptcha
@pytest.mark.django_db
def test_error_tecnico_validacion_envio_mail(client):
    with patch("app_principal.views.requests.post", side_effect=Exception("Error al tratar de validar")):
        response = client.post(reverse("app_principal:enviar_mail_personalizado"),
            {"g-recaptcha-response": "fake-token","nombre_completo": "Nombre Apellido", "email":"email@hotmail.com", "telefono":"345678", "consulta":"Esta es una consulta de prueba"},
            follow=True
        )
    messages = list(get_messages(response.wsgi_request))
    assert any("No se pudo verificar la seguridad por un inconveniente técnico. Por favor, intentá nuevamente en unos minutos." in str(message) for message in messages)

# Test para probar el error de la falta del token en envío de mail
@pytest.mark.django_db
def test_error_token_recaptcha_envio_mail(client):
    with patch("app_principal.views.requests.post") as mock_recaptcha, \
         patch("app_principal.views.EmailMultiAlternatives.send") as mock_send:
        # Simula captcha válido
        mock_recaptcha.return_value.json.return_value = {"success": True}
        # Simula envío exitoso de mail
        mock_send.return_value = 0
        response = client.post(reverse("app_principal:enviar_mail_personalizado"),
            {"nombre_completo": "Nombre Apellido", "email":"email@hotmail.com", "telefono":"345678", "consulta":"Esta es una consulta de prueba"},
            follow=True
        )
    assert response.status_code == 200
    messages = list(get_messages(response.wsgi_request))
    assert any("Completá la verificación de seguridad." in str(message) for message in messages)

# Test para probar el error en envío de mail en alguna parte del proceso
@pytest.mark.django_db
def test_error_envio_mail(client):
    with patch("app_principal.views.requests.post") as mock_recaptcha, \
         patch("app_principal.views.EmailMultiAlternatives.send") as mock_send:
        # Simula captcha válido
        mock_recaptcha.return_value.json.return_value = {"success": True}
        # Simula envío exitoso de mail
        mock_send.return_value = 0
        response = client.post(reverse("app_principal:enviar_mail_personalizado"),
            {"g-recaptcha-response": "fake-token","nombre_completo": "Nombre Apellido", "email":"email@hotmail.com", "telefono":"345678", "consulta":"Esta es una consulta de prueba"},
            follow=True
        )
    messages = list(get_messages(response.wsgi_request))
    assert any("No se ha podido enviar el correo a causa de un error" in str(message) for message in messages)








############################################## Tests sección "Novedades" #########################################


## Tests para todo lo relacionado con las noticias ##

# Test para probar la página detalle noticia con datos válidos
@pytest.mark.django_db
def test_pagina_detalle_noticia_valido(client):
    # Carga un objeto a la base de datos y lo guarda en la variable para usarlo después
    instance=NoticiaFactory.create()
    # Realiza un get con el argumento esperado correcto
    response = client.get(reverse("app_principal:detalle_noticia", args=[instance.id]))
    assert response.status_code == 200
    # Convierte a un string Unicode usando la codificación utf-8
    content = response.content.decode()
    # Compruenba que el título del objeto cargado anteriormente se encuentre en el contenido recibido 
    # y convertido a texto anteriormente
    assert instance.titulo in content
    assert "detalle_noticia.html" in [template.name for template in response.templates]

    if instance and hasattr(instance, "imagen") and instance.imagen:
        ruta = instance.imagen.path
        if os.path.exists(ruta):
            try:
                os.remove(ruta)
            except Exception as e:
                print(f"No se pudo eliminar el archivo {ruta}: {e}")
    
# Test para probar la página detalle noticia con datos inválidos
@pytest.mark.django_db
def test_pagina_detalle_noticia_no_valido(client):
    # Realiza un get con el argumento esperado incorrecto
    response = client.get(reverse("app_principal:detalle_noticia", args=[5]))
    assert response.status_code == 404

# Test para probar la página noticia sin noticias. En la vista que se evalúa en este test solo 
# se tiene pasarian las tres últimas noticias, las demás se cargan desde otra vista. La de filtrar noticias
@pytest.mark.django_db
def test_pagina_noticias_sin_info(client):
    response = client.get(reverse("app_principal:noticias"))
    assert response.status_code == 200
    assert "noticias.html" in [template.name for template in response.templates]
    assert list(response.context["noticias"])== []

# Test para probar la página noticia con noticias. En la vista que se evalúa en este test solo 
# se tiene pasarian las tres últimas noticias, las demás se cargan desde otra vista. La de filtrar noticias
@pytest.mark.django_db
def test_pagina_noticias_con_datos(client):
    # Carga varias elementos en la base de datos. Se hace de esta forma porque no se necesitan datos especificos
    # en los objetos o un solo elemento como en casos anteriores.
    grupo=NoticiaFactory.create_batch(4)
    response = client.get(reverse("app_principal:noticias"))
    assert response.status_code == 200
    assert "noticias.html" in [template.name for template in response.templates]
    assert list(response.context["noticias"])
    # Comprueba que la lista recibida tenga solo tres elementos porque solo se pasan como máximo las
    # últimas tres noticias, las demás se pasan por otra vista
    assert len(list(response.context["noticias"])) == 3

    # Elimina todas las imágenes de noticias que se usaron para el test
    for elemento in grupo:
        if elemento and hasattr(elemento, "imagen") and elemento.imagen:
            ruta = elemento.imagen.path
            if os.path.exists(ruta):
                try:
                    os.remove(ruta)
                except Exception as e:
                    print(f"No se pudo eliminar el archivo {ruta}: {e}")


## Tests para todo lo relacionado con los eventos ##

# Test para probar la página eventos. En este caso no se pasan algunos elementos como en la vista de noticias
# y se pasan todos los eventos directamente por otra vista que es la de filtrar eventos
@pytest.mark.django_db
def test_pagina_eventos(client):
    response = client.get(reverse("app_principal:eventos"))
    assert response.status_code == 200
    assert "eventos.html" in [template.name for template in response.templates]

# Test para probar el calendario de eventos con eventos con categoria.
@pytest.mark.django_db
def test_evento_con_categoria_calendario(client):
    evento_prueba=EventoFactory.create()
    response = client.get(reverse("app_principal:eventos_calendario"))
    assert response.status_code == 200
    # Convierte la respuesta json a un objeto de python y lo guarda en una variable
    data = response.json()
    # Comprueba que el objeto sea una lista como se espera
    assert isinstance(data, list)
    # Comprueba que la lista tenga un elemento
    assert len(data) == 1
    # Obtiene el primer evento
    evento_json = data[0]
    # Comprueba el título del evento obtenido con el esperado, en este caso, title es de FullCalendar
    assert evento_json["title"] == "Evento original"
    # Convierte la hora de string al formato esperado y la guarda en variable
    hora=datetime.time.fromisoformat(evento_prueba.hora)
    # Combina la fecha-hora y las convierte al formato esperado
    esperado = datetime.datetime.combine(evento_prueba.fecha, hora).isoformat()
    # Comprueba la fecha-hora del evento obtenido con el esperado, en este caso, start es de FullCalendar
    assert evento_json["start"] == esperado

    if evento_prueba and hasattr(evento_prueba, "imagen") and evento_prueba.imagen:
        ruta = evento_prueba.imagen.path
        if os.path.exists(ruta):
            try:
                os.remove(ruta)
            except Exception as e:
                print(f"No se pudo eliminar el archivo {ruta}: {e}")

# Test para probar el calendario de eventos con eventos sin categoria
@pytest.mark.django_db
def test_evento_sin_categoria_calendario(client):
    evento_prueba=EventoFactory.create(categoria=None)
    response = client.get(reverse("app_principal:eventos_calendario"))
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    evento_json = data[0]
    assert evento_json["title"] == "Evento original"
    # Comprueba que el color sea el que se asigna por defecto si el evento no tiene categoria cargada
    assert evento_json["color"] == "#c64d4d"
    hora=datetime.time.fromisoformat(evento_prueba.hora)
    esperado = datetime.datetime.combine(evento_prueba.fecha, hora).isoformat()
    assert evento_json["start"] == esperado

    if evento_prueba and hasattr(evento_prueba, "imagen") and evento_prueba.imagen:
        ruta = evento_prueba.imagen.path
        if os.path.exists(ruta):
            try:
                os.remove(ruta)
            except Exception as e:
                print(f"No se pudo eliminar el archivo {ruta}: {e}")

# Test para probar el calendario de eventos sin eventos
@pytest.mark.django_db
def test_evento_calendario_sin_info(client):
    response = client.get(reverse("app_principal:eventos_calendario"))
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert data == []
    

## Tests para otros aspectos relacionados con las noticias y los eventos ##

# Fixture con información para tests de vistas donde se obtienen las categorias
@pytest.fixture
def info_vistas_obtener_categorias():
    return [
        {
            "url": "app_principal:obtener_categorias_eventos",
            "factory":CategoriaEventoFactory,
            "caso":"obtener_categorias_eventos",
        },
        {
            "url": "app_principal:obtener_categorias_noticias",
            "factory":CategoriaNoticiaFactory,
            "caso":"obtener_categorias_noticias",
        },
    ]     

# Test para probar las vistas para obtener categorias sin categorias cargadas
@pytest.mark.django_db
def test_obtener_categorias_sin_info(client, info_vistas_obtener_categorias, subtests):
    for opcion in info_vistas_obtener_categorias:
        with subtests.test(vista=opcion["caso"]):
            response = client.get(reverse(opcion["url"]))
            assert response.status_code == 200
            datos= response.json()
            assert isinstance(datos, list)
            assert len(datos) == 0

# Test para probar las vistas para obtener categorias con categorias cargadas
@pytest.mark.django_db
def test_obtener_categorias_con_info(client, info_vistas_obtener_categorias, subtests):
    for opcion in info_vistas_obtener_categorias:
        with subtests.test(vista=opcion["caso"]):
            opcion["factory"].create()
            response = client.get(reverse(opcion["url"]))
            assert response.status_code == 200
            datos= response.json()
            assert isinstance(datos, list)
            assert len(datos) == 1
            assert "id" in datos[0]
            assert "descripcion" in datos[0]


# Fixture con información para tests de vistas donde se filtra según diversos campos
@pytest.fixture
def info_vistas_filtrados():
    return [
        {
            "url": "app_principal:filtrar_eventos",
            "factory":EventoFactory,
            "factory_complementario":CategoriaEventoFactory,
            "elementos":"eventos",
            "caso":"filtrar_eventos",
        },
        {
            "url": "app_principal:filtrar_noticias",
            "factory":NoticiaFactory,
            "factory_complementario":CategoriaNoticiaFactory,
            "elementos":"noticias",
            "caso":"filtrar_noticias",
        },
        
    ]     

# Test para probar las vistas para filtrar el contenido sin definir valores en los filtros
# Afecta a todos los eventos y todas las noticias ignorando las tres útlimas que se cargaron
@pytest.mark.django_db
def test_filtrar_sin_filtro(client, info_vistas_filtrados, subtests):
    for opcion in info_vistas_filtrados:
        with subtests.test(vista=opcion["caso"]):
            # Se cargan siete elementos para tener varias páginas. La cantidad de elementos es dos por página
            # Se carga esa cantidad porque para el caso de las noticias se necesitan tener mas de cinco elementos
            # debido a que las últimas tres cargadas no se tienen en cuenta porque se pasan en otra vista y en caso
            # de tener menos noticias no se llegaria a contar con más de una página
            grupo=opcion["factory"].create_batch(20)
            response = client.get(reverse(opcion["url"]))
            assert response.status_code == 200
            datos= response.json()
            assert opcion["elementos"] in datos
            assert isinstance(datos[opcion["elementos"]], list)
            assert len(datos[opcion["elementos"]]) == 10
            # Comprueba que se tenga una página siguiente
            assert datos["has_next"] is True
            # Comprueba que se este en la página 1
            assert datos["current_page"] == 1

            for elemento in grupo:
                if elemento and hasattr(elemento, "imagen") and elemento.imagen:
                    ruta = elemento.imagen.path
                    if os.path.exists(ruta):
                        try:
                            os.remove(ruta)
                        except Exception as e:
                            print(f"No se pudo eliminar el archivo {ruta}: {e}")
                
# Test para probar las vistas para filtrar el contenido según una categoria
# Afecta a todos los eventos y todas las noticias ignorando las tres útlimas que se cargaron
@pytest.mark.django_db
def test_filtrar_por_categoria(client, info_vistas_filtrados, subtests):
     for opcion in info_vistas_filtrados:
        with subtests.test(vista=opcion["caso"]):
            grupo=opcion["factory"].create_batch(6)
            categoria_comprobar = opcion["factory_complementario"].create(descripcion="Deportes")
            elemento_comprobar=opcion["factory"].create(categoria=categoria_comprobar)
            # Realiza un get con la ruta y la categoria según la cual se quiere filtrar
            response = client.get(reverse(opcion["url"]), {"categoria": categoria_comprobar.id})
            assert response.status_code == 200
            data = response.json()
            # Comprueba que todos los elementos obtenidos tengan la categoria seleccionada
            assert all(elemento["categoria"] == "Deportes" for elemento in data[opcion["elementos"]])
            # Comprueba que en los elementos obtenidos se encuentre el que fue creado con esa categoria
            assert any(elemento["pk"] == elemento_comprobar.pk for elemento in data[opcion["elementos"]])

            for elemento in grupo:
                if elemento and hasattr(elemento, "imagen") and elemento.imagen:
                    ruta = elemento.imagen.path
                    if os.path.exists(ruta):
                        try:
                            os.remove(ruta)
                        except Exception as e:
                            print(f"No se pudo eliminar el archivo {ruta}: {e}")
            if elemento_comprobar and hasattr(elemento_comprobar, "imagen") and elemento_comprobar.imagen:
                ruta = elemento_comprobar.imagen.path
                if os.path.exists(ruta):
                    try:
                        os.remove(ruta)
                    except Exception as e:
                        print(f"No se pudo eliminar el archivo {ruta}: {e}")

# Test para probar las vistas para filtrar contenido según un rango de fechas
# Afecta a todos los eventos y todas las noticias ignorando las tres útlimas que se cargaron
@pytest.mark.django_db
def test_filtrar_por_fecha(client, info_vistas_filtrados, subtests):
     for opcion in info_vistas_filtrados:
        with subtests.test(vista=opcion["caso"]):
            grupo= opcion["factory"].create_batch(6)
            # Crea un elemento con una fecha específica
            elemento_comprobar=opcion["factory"].create(fecha=datetime.date.fromisoformat("2024-06-12"))
            # Define el rango de fechas segun el cual filtrar
            fecha_desde="2024-06-01"
            fecha_hasta="2024-06-22"
            # Realiza un get con la ruta y el rango de fechas según la cual se quiere filtrar
            response = client.get(reverse(opcion["url"]), {"desde": fecha_desde, "hasta":fecha_hasta})
            assert response.status_code == 200
            data = response.json()
            # Comprueba que todos los elementos obtenidos se encuentren en el rango de fechas
            assert all(elemento["fecha"] >= "2024-06-01" and elemento["fecha"] <= "2024-06-22" for elemento in data[opcion["elementos"]])
            # Comprueba que en los elementos obtenidos se encuentre el que fue creado con la fecha entre el rango definido
            assert any(elemento["pk"] == elemento_comprobar.pk for elemento in data[opcion["elementos"]])

            for elemento in grupo:
                if elemento and hasattr(elemento, "imagen") and elemento.imagen:
                    ruta = elemento.imagen.path
                    if os.path.exists(ruta):
                        try:
                            os.remove(ruta)
                        except Exception as e:
                            print(f"No se pudo eliminar el archivo {ruta}: {e}")
            if elemento_comprobar and hasattr(elemento_comprobar, "imagen") and elemento_comprobar.imagen:
                ruta = elemento_comprobar.imagen.path
                if os.path.exists(ruta):
                    try:
                        os.remove(ruta)
                    except Exception as e:
                        print(f"No se pudo eliminar el archivo {ruta}: {e}")

# Test para probar la paginación en los eventos y las noticias
# Afecta a todos los eventos y todas las noticias ignorando las tres útlimas que se cargaron
@pytest.mark.django_db
def test_filtrar_paginacion(client, info_vistas_filtrados, subtests):
     for opcion in info_vistas_filtrados:
        with subtests.test(vista=opcion["caso"]):
            grupo=opcion["factory"].create_batch(20)
            # Realiza un get con la ruta y la página seleccionada
            response = client.get(reverse(opcion["url"]), {"page": 2})
            assert response.status_code == 200
            data = response.json()
            assert data["current_page"] == 2
            assert opcion["elementos"] in data
            # Comprueba que se devuelve un máximo de dos noticias
            assert len(data[opcion["elementos"]]) <= 10
            assert data["has_previous"] is True

            for elemento in grupo:
                if elemento and hasattr(elemento, "imagen") and elemento.imagen:
                    ruta = elemento.imagen.path
                    if os.path.exists(ruta):
                        try:
                            os.remove(ruta)
                        except Exception as e:
                            print(f"No se pudo eliminar el archivo {ruta}: {e}")







############################################## Tests sección "Nuestro trabajo" #########################################


## Tests para todo lo relacionado con las áreas ##

# Test para probar la página áreas.
@pytest.mark.django_db
def test_pagina_areas(client):
    response = client.get(reverse("app_principal:areas"))
    assert response.status_code == 200
    assert "areas.html" in [template.name for template in response.templates]


## Tests para todo lo relacionado con los talleres ##

# Test para probar la página talleres.
@pytest.mark.django_db
def test_pagina_talleres(client):
    response = client.get(reverse("app_principal:talleres"))
    assert response.status_code == 200
    assert "talleres.html" in [template.name for template in response.templates]

# Test para probar la página detalle taller con datos válidos
@pytest.mark.django_db
def test_pagina_detalle_taller_valido_sin_imagenes(client):
    # Carga un objeto a la base de datos y lo guarda en la variable para usarlo después
    instance=TallerFactory.create()
    # Realiza un get con el argumento esperado correcto
    response = client.get(reverse("app_principal:detalle_taller", args=[instance.id]))
    assert response.status_code == 200
    # Convierte a un string Unicode usando la codificación utf-8
    content = response.content.decode()
    # Compruenba que el título del objeto cargado anteriormente se encuentre en el contenido recibido 
    # y convertido a texto anteriormente
    assert instance.titulo in content
    assert "detalle_taller.html" in [template.name for template in response.templates]

    if instance and hasattr(instance, "imagen") and instance.imagen:
        ruta = instance.imagen.path
        if os.path.exists(ruta):
            try:
                os.remove(ruta)
            except Exception as e:
                print(f"No se pudo eliminar el archivo {ruta}: {e}")

# Test para probar la página detalle taller con datos válidos
@pytest.mark.django_db
def test_pagina_detalle_taller_valido_con_imagenes(client):
    # Carga un objeto a la base de datos y lo guarda en la variable para usarlo después
    instance=TallerFactory.create()
    imagenes_extras=ImagenExtraFactory.create_batch(3, taller=instance)
    # Realiza un get con el argumento esperado correcto
    response = client.get(reverse("app_principal:detalle_taller", args=[instance.id]))
    assert response.status_code == 200
    # Convierte a un string Unicode usando la codificación utf-8
    content = response.content.decode()
    # Compruenba que el título del objeto cargado anteriormente se encuentre en el contenido recibido 
    # y convertido a texto anteriormente
    assert instance.titulo in content
    for imagen in imagenes_extras:
        assert imagen.titulo in content
    assert "detalle_taller.html" in [template.name for template in response.templates]

    if instance and hasattr(instance, "imagen") and instance.imagen:
        ruta = instance.imagen.path
        if os.path.exists(ruta):
            try:
                os.remove(ruta)
            except Exception as e:
                print(f"No se pudo eliminar el archivo {ruta}: {e}")
    for imagen_extra in imagenes_extras:
        if imagen_extra and hasattr(imagen_extra, "direccion") and imagen_extra.direccion:
            ruta = imagen_extra.direccion.path
            if os.path.exists(ruta):
                try:
                    os.remove(ruta)
                except Exception as e:
                    print(f"No se pudo eliminar el archivo {ruta}: {e}")
                
# Test para probar la página detalle taller con datos inválidos
@pytest.mark.django_db
def test_pagina_detalle_taller_no_valido(client):
    # Realiza un get con el argumento esperado incorrecto
    response = client.get(reverse("app_principal:detalle_taller", args=[5]))
    assert response.status_code == 404


## Tests para otros aspectos relacionados con las áreas y los talleres ##

# Fixture con información para tests de vistas donde se filtra según diversos campos
@pytest.fixture
def info_vistas_filtrados_nuestro_trabajo():
    return [
        {
            "url": "app_principal:filtrar_areas",
            "factory":AreaFactory,
            "elementos":"areas",
            "caso":"filtrar_areas",
        },
        {
            "url": "app_principal:filtrar_talleres",
            "factory":TallerFactory,
            "elementos":"talleres",
            "caso":"filtrar_talleres",
        },
        
    ]     

# Test para probar las vistas para filtrar el contenido sin definir valores en los filtros
@pytest.mark.django_db
def test_filtrar_sin_filtro_nuestro_trabajo(client, info_vistas_filtrados_nuestro_trabajo, subtests):
    for opcion in info_vistas_filtrados_nuestro_trabajo:
        with subtests.test(vista=opcion["caso"]):
            # Se cargan siete elementos para tener varias páginas. La cantidad de elementos es dos por página
            # Se carga esa cantidad porque para el caso de las noticias se necesitan tener mas de cinco elementos
            # debido a que las últimas tres cargadas no se tienen en cuenta porque se pasan en otra vista y en caso
            # de tener menos noticias no se llegaria a contar con más de una página
            grupo=opcion["factory"].create_batch(20)
            response = client.get(reverse(opcion["url"]))
            assert response.status_code == 200
            datos= response.json()
            assert opcion["elementos"] in datos
            assert isinstance(datos[opcion["elementos"]], list)
            assert len(datos[opcion["elementos"]]) == 10
            # Comprueba que se tenga una página siguiente
            assert datos["has_next"] is True
            # Comprueba que se este en la página 1
            assert datos["current_page"] == 1

            for elemento in grupo:
                if elemento and hasattr(elemento, "imagen") and elemento.imagen:
                    ruta = elemento.imagen.path
                    if os.path.exists(ruta):
                        try:
                            os.remove(ruta)
                        except Exception as e:
                            print(f"No se pudo eliminar el archivo {ruta}: {e}")

# Test para probar la paginación en las áreas y los talleres.
@pytest.mark.django_db
def test_filtrar_paginacion_nuestro_trabajo(client, info_vistas_filtrados_nuestro_trabajo, subtests):
     for opcion in info_vistas_filtrados_nuestro_trabajo:
        with subtests.test(vista=opcion["caso"]):
            grupo=opcion["factory"].create_batch(20)
            # Realiza un get con la ruta y la página seleccionada
            response = client.get(reverse(opcion["url"]), {"page": 2})
            assert response.status_code == 200
            data = response.json()
            assert data["current_page"] == 2
            assert opcion["elementos"] in data
            # Comprueba que se devuelve un máximo de dos noticias
            assert len(data[opcion["elementos"]]) <= 10
            assert data["has_previous"] is True

            for elemento in grupo:
                if elemento and hasattr(elemento, "imagen") and elemento.imagen:
                    ruta = elemento.imagen.path
                    if os.path.exists(ruta):
                        try:
                            os.remove(ruta)
                        except Exception as e:
                            print(f"No se pudo eliminar el archivo {ruta}: {e}")
