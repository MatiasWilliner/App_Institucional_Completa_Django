// Función para abrir el modal de creación
function abrirModalCreacion(url){
	$('#modal-creacion').load(url,function(){
		$(this).modal('show');
	});
}

// Función para abrir el modal de edición
function abrirModalEdicion(url){
	$('#modal-edicion').load(url,function(){
		$(this).modal('show');
	});
}

// Función para abrir el modal de eliminación
function abrirModalEliminacion(url){
	$('#modal-eliminacion').load(url,function(){
		$(this).modal('show');
	});
}

// Función para mostrar alertas segun el reulstado de las operaciones de ABM
function mostrarAlerta(tipo, mensaje) {
  	var alerta = '<div class="alert alert-' + tipo + ' alert-dismissible" role="alert">' +
    '<button type="button" class="close" data-dismiss="alert"><span>&times;</span></button>' +
    mensaje + '</div>';
  	$('#mensaje-alerta').html(alerta);
}

// Función para reducir el texto al mostrarlo en las páginas de ABM
function truncarTexto(texto, max = 50) {
    return texto.length > max ? texto.substring(0, max) + '...' : texto;
}

// Función para mostrar la fecha con formato adecuado en las páginas de ABM 
function formatearFecha(fechaStr) {
    const fecha = new Date(fechaStr + 'T00:00:00');
    return fecha.toLocaleDateString('es-AR', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
    });
}

// Función para mostrar la hora con formato adecuado en las páginas de ABM 
function formatearHora(hora) {
	if (!hora) return '';
	const partes = hora.split(':');
	if (partes.length < 2) return hora; // si no tiene minutos, devolvemos tal cual

	// Agregamos cero a la izquierda si hace falta
	const horaFormateada = partes[0].padStart(2, '0');
	const minutosFormateados = partes[1].padStart(2, '0');

	return `${horaFormateada}:${minutosFormateados}`;
}

$(document).ajaxComplete(function(event, xhr, settings) {
    // Si Django redirige al login
    if (xhr.status === 302 || xhr.responseText.includes('name="username"') && xhr.responseText.includes('csrfmiddlewaretoken')) {
        // Cierra todos los modales abiertos
        $('.modal').modal('hide');
        // Redirige al login
        window.location.href = '/iniciar_sesion';
    }
});