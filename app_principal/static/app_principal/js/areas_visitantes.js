// Función principal para cargar areas con páginación
function listarAreasFiltradas(page = 1) {
    $.ajax({
        url: '/filtrar_areas',
        type: 'GET',
        data: {
            page: page,
        },
        dataType: 'json',
        success: function (response) {
            const contenedor = $('#contenedor-areas');
            contenedor.empty();
            if (response.areas.length === 0) {
                contenedor.html('<p class="text-center">No hay areas para este filtro.</p>');
                return;
            }
            response.areas.forEach(area => {
                const tarjeta = `
                    <div class="container card-body-areas-borde">
                        <div class="card">
                            <div class="row">
                                <div class="col-md-4 centrar">
                                    <img src="${area.imagen_url}" class="imagen-areas" alt="Imagen de la area">
                                </div>
                                <div class="col-md-8">
                                    <div class="row">
                                        <div class="col-md-12">
                                            <h3 class="card-title-areas">${area.nombre}</h3>
                                            <p class="card-text-areas">${area.descripcion}</p>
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
            $('#contenedor-areas').html('<p class="text-danger">Error al cargar las areas.</p>');
        }
    });
}

// Función para aplicar filtros
function aplicarFiltros() {
    listarAreasFiltradas();
}

// Ejecutar al cargar la página
$(document).ready(function () {
    listarAreasFiltradas();
    $('#prev-page').on('click', function () {
        if (paginaActual > 1) {
            listarAreasFiltradas(paginaActual - 1);
        }
    });
    $('#next-page').on('click', function () {
        listarAreasFiltradas(paginaActual + 1);
    });
});