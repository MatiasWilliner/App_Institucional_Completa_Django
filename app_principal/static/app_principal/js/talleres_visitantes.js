// Función principal para cargar talleres con páginación
function listarTalleresFiltrados(page = 1) {
    $.ajax({
        url: '/filtrar_talleres',
        type: 'GET',
        data: {
            page: page,
        },
        dataType: 'json',
        success: function (response) {
            const contenedor = $('#contenedor-talleres');
            contenedor.empty();
            if (response.talleres.length === 0) {
                contenedor.html('<p class="text-center">No hay talleres.</p>');
                return;
            }
            response.talleres.forEach(taller => {
                const descripcion = taller.descripcion.length > 100
                    ? taller.descripcion.slice(0, 100) + '...'
                    : taller.descripcion;
                const tarjeta = `
                    <div class="container card-body-areas-borde">
                        <div class="card">
                            <div class="row">
                                <div class="col-md-4 centrar">
                                    <img src="${taller.imagen_url}" class="imagen-areas" alt="Imagen de la taller">
                                </div>
                                <div class="col-md-8">
                                    <div class="row">
                                        <div class="col-md-12">
                                            <h3 class="card-title-areas">${taller.titulo}</h3>
                                            <p class="card-text-areas">${descripcion}</p>
                                        </div>
                                    </div>
                                    <div class="row centrar">
                                        <div class="col-md-6">
                                        </div>
                                        <div class="col-md-6">
                                            <a href="/detalle_taller/${taller.pk}" class="btn btn-areas">Ver más...</a>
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
            $('#contenedor-talleres').html('<p class="text-danger">Error al cargar las talleres.</p>');
        }
    });
}

// Ejecutar al cargar la página
$(document).ready(function () {
    listarTalleresFiltrados();
    $('#prev-page').on('click', function () {
        if (paginaActual > 1) {
            listarTalleresFiltrados(paginaActual - 1);
        }
    });
    $('#next-page').on('click', function () {
        listarTalleresFiltrados(paginaActual + 1);
    });
});