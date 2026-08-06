// Función para mostrar la fecha con formato adecuado en las páginas de ABM 
function formatearFecha(fechaStr) {
    const fecha = new Date(fechaStr + 'T00:00:00');
    return fecha.toLocaleDateString('es-AR', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
    });
}

// Función para cargar categorías
function cargarCategorias() {
    $.ajax({
        url: '/obtener_categorias_eventos',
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

// Función principal para cargar eventos con paginación
function listarEventosFiltrados(page = 1) {
    const categoria_id = $('#filtro-categorias').val();
    const fecha_desde = $('#fecha-desde').val();
    const fecha_hasta = $('#fecha-hasta').val();
    $.ajax({
        url: '/filtrar_eventos',
        type: 'GET',
        data: {
            page: page,
            categoria: categoria_id,
            desde: fecha_desde,
            hasta: fecha_hasta
        },
        dataType: 'json',
        success: function (response) {
            const contenedor = $('#contenedor-eventos');
            contenedor.empty();
            if (response.eventos.length === 0) {
                contenedor.html('<p class="text-center">No hay eventos para este filtro.</p>');
                return;
            }
            response.eventos.forEach(evento => {
                const fecha = formatearFecha(evento.fecha)
                const tarjeta = `
                    <div class="container card-body-borde-noticias">
				<div class="card">
					<div class="row">
						<div class="col-md-4 centrar">
							<img src="${evento.imagen_url}" class="imagen-eventos centrar-imagen" alt="Imagen del evento">
						</div>
						<div class="col-md-8">
							<p class="badge badge-noticias" style="background-color: ${evento.color_categoria};">${evento.categoria}</p>
							<h3 class="card-title-noticias">${evento.titulo}</h3>
							<br>
							<div class="row centrar">
								<div class="col-md-1"></div>
								<div class="col-md-3">
									<p class="card-item-eventos">Fecha: ${fecha} </p>
								</div>
								<div class="col-md-3">
									<p class="card-item-eventos">Hora: ${evento.hora} </p>
								</div>
								<div class="col-md-4">
									<p class="card-item-eventos">Modalidad: ${evento.modalidad} </p>
								</div>
								<div class="col-md-1"></div>
							</div>
							<br>
							<p class="card-item-eventos">Ubicación: ${evento.lugar}</p>
							<p class="card-text-noticias">${evento.descripcion}</p>
                            ${evento.formulario ? `
                                <div class="row centrar">
                                    <a href="${evento.formulario}" class="btn btn-noticias">¡Inscribite!</a>
                                </div>
                                ` : ''
                            }
						</div>
					</div>
				</div>
			</div><br>
                `;
                contenedor.append(tarjeta);
            });
            paginaActual = response.current_page;
            $('#pagina-actual').text(paginaActual);
            $('#prev-page').prop('disabled', !response.has_previous);
            $('#next-page').prop('disabled', !response.has_next);
        },
        error: function () {
            $('#contenedor-eventos').html('<p class="text-danger">Error al cargar eventos.</p>');
        }
    });
}

// Función para aplicar los filtros
function aplicarFiltros() {
    listarEventosFiltrados();
}

// Configuración del calendario
document.addEventListener('DOMContentLoaded', function () {
    var calendarEl = document.getElementById('calendar');
    var calendar = new FullCalendar.Calendar(calendarEl, {
        noEventsContent: 'No hay eventos disponibles',
        initialView: 'dayGridMonth',
        locale: 'es',
        dayMaxEventRows: true,
        moreLinkContent: function(args) {
            return `+${args.num} más`;
        },
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,listMonth'
        },
        buttonText: {
            today: 'Hoy',
            month: 'Mes',
            listMonth: 'Agenda',
        },
        events:'/eventos_calendario/',
        eventDidMount: function(info) {
            info.el.setAttribute('title', info.event.title);
        },
         eventClick: function(info) {
            info.jsEvent.preventDefault();
        }
    });
    calendar.render();
});

// Ejecutar al cargar la página
$(document).ready(function () {
    cargarCategorias();
    listarEventosFiltrados();
    $('#filtro-categorias, #fecha-desde, #fecha-hasta').on('change', aplicarFiltros);
    $('#prev-page').on('click', function () {
        if (paginaActual > 1) {
            listarEventosFiltrados(paginaActual - 1);
        }
    });
    $('#next-page').on('click', function () {
        listarEventosFiltrados(paginaActual + 1);
    });
});
