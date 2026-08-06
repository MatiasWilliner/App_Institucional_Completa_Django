
// Función para cargar categorías
function cargarCategorias() {
    $.ajax({
        url: '/obtener_categorias_noticias',
        type: 'GET',
        dataType: 'json',
        success: function (categorias) {
            const select = $('#filtro-categorias');
            categorias.forEach(cat => {
                select.append(`<option value="${cat.id}">${cat.descripcion}</option>`);
            });
        },
        error: function () {
            console.error('Error al cargar categorías');
        }
    });
}

// Función principal para cargar noticias con páginación
function listarNoticiasFiltradas(page = 1) {
    const categoria_id = $('#filtro-categorias').val();
    const fecha_desde = $('#fecha-desde').val();
    const fecha_hasta = $('#fecha-hasta').val();
    $.ajax({
        url: '/filtrar_noticias',
        type: 'GET',
        data: {
            page: page,
            categoria: categoria_id,
            desde: fecha_desde,
            hasta: fecha_hasta
        },
        dataType: 'json',
        success: function (response) {
            const contenedor = $('#contenedor-noticias');
            contenedor.empty();
            if (response.noticias.length === 0) {
                contenedor.html('<p class="text-center">No hay noticias para este filtro.</p>');
                return;
            }
            response.noticias.forEach(noticia => {
                const descripcion = noticia.descripcion.length > 100
                    ? noticia.descripcion.slice(0, 100) + '...'
                    : noticia.descripcion;
                const tarjeta = `
                    <div class="container card-body-borde-noticias">
                        <div class="card">
                            <div class="row">
                                <div class="col-md-4 centrar">
                                    <img src="${noticia.imagen_url}" class="card-imagen-noticias imagen-noticias" alt="Imagen de la noticia">
                                </div>
                                <div class="col-md-8">
                                    <div class="row">
                                        <div class="col-md-12">
                                            <p class="badge badge-noticias" style="background-color: ${noticia.color_categoria};">
                                                ${noticia.categoria}
                                            </p>
                                            <h3 class="card-title-noticias">${noticia.titulo}</h3>
                                            <p class="card-text-noticias">${descripcion}</p>
                                        </div>
                                    </div>
                                    <div class="row centrar">
                                        <div class="col-md-6">
                                        </div>
                                        <div class="col-md-6">
                                            <a href="/detalle_noticia/${noticia.pk}" class="btn btn-noticias">Ver más...</a>
				                        </div>  
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div><br>
                `;
                contenedor.append(tarjeta);
            });

            // Actualizar paginación
            paginaActual = response.current_page;
            $('#pagina-actual').text(paginaActual);
            $('#prev-page').prop('disabled', !response.has_previous);
            $('#next-page').prop('disabled', !response.has_next);
        },
        error: function () {
            $('#contenedor-noticias').html('<p class="text-danger">Error al cargar las noticias.</p>');
        }
    });
}

// Función para aplicar filtros
function aplicarFiltros() {
    listarNoticiasFiltradas();
}

// Ejecutar al cargar la página
$(document).ready(function () {
    cargarCategorias();
    listarNoticiasFiltradas();
    $('#filtro-categorias, #fecha-desde, #fecha-hasta').on('change', aplicarFiltros);
    $('#prev-page').on('click', function () {
        if (paginaActual > 1) {
            listarNoticiasFiltradas(paginaActual - 1);
        }
    });
    $('#next-page').on('click', function () {
        listarNoticiasFiltradas(paginaActual + 1);
    });
});