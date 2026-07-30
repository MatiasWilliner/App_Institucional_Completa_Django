// Función para generar las filas de la tabla
function generarFila(evento) {
	const titulo = truncarTexto(evento.titulo || '', 50);
	const categoria = evento.categoria || '';
	const fecha = formatearFecha(evento.fecha)
	const hora =  formatearHora(evento.hora)
	const modalidad = evento.modalidad
	const lugar = evento.lugar
	const imagen = evento.imagen_url ? `<img src="${evento.imagen_url}" class="imagen-tabla">` : '';

	return `
		<tr>
			<td>${titulo}</td>
			<td>${categoria}</td>
			<td data-order="${evento.fecha}">${fecha}</td>
			<td>${hora}</td>
			<td>${modalidad}</td>
			<td>${lugar}</td>
			<td>${imagen}</td>
			<td class="btns">
				<button class="btn btn-sm btn-accion btn-editar"
					onclick="abrirModalEdicion('editar_evento/${evento.pk}');">
					<i class="bi bi-pencil-square"></i>
				</button>
				<button class="btn btn-sm btn-accion btn-eliminar"
					onclick="abrirModalEliminacion('eliminar_evento/${evento.pk}');">
					<i class="bi bi-trash3"></i>
				</button>
			</td>
		</tr>
	`;
}

// Función para armar el DataTable y obtener los eventos
function listarEventos(){
	$.ajax({
		url:"/listado_eventos_ajax",
		type:"get",
		dataType:"json",
		success:function(response){
			if($.fn.DataTable.isDataTable('#tabla_eventos')){
				$('#tabla_eventos').DataTable().destroy();
			}
			$('#tabla_eventos tbody').html("");
			response.forEach(function (noticia) {
				const fila = generarFila(noticia);
				$('#tabla_eventos tbody').append(fila);
			});
			$('#tabla_eventos').DataTable({
				language: {
					decimal: "",
					emptyTable: "No hay información",
					info: "Mostrando registros del _START_ al _END_ de _TOTAL_ registros",
					infoEmpty: "Mostrando registros del 0 al 0 de 0 registros",
					infoFiltered: "(Filtrado de _MAX_ registros)",
					infoPostFix: "",
					thousands: ",",
					lengthMenu: "Mostrar _MENU_ registros por página",
					loadingRecords: "Cargando...",
					processing: "Procesando...",
					search: "Buscar:",
					zeroRecords: "Sin resultados encontrados",
					paginate: {
						first: "<<",
						last: ">>",
						next: ">",
						previous: "<",
					},
				},
				stateSave: true,
				order: [],
				columnDefs: [
					{
						targets: [1,5,6,7],
						orderable: false
					}
				],
				lengthMenu: [ 
					[5, 10, 25, 50], [5, 10, 25, 50] 
				],
				dom: "<'row'<'col-sm-6'l><'col-sm-6'f>>" + 
					"<'row'<'col-sm-12'tr>>" + 
					"<'row'<'col-sm-6'i><'col-sm-6'p>>",
				pageLength: 5,
			});	
		},
		error:function(error){
			mostrarAlerta('danger', 'Ocurrió un error inesperado. Intente nuevamente.');
		}
	});
}

// Función para cargar un evento
function crear() {
	var form = $('#form_creacion');
	var formData = new FormData(form[0]);
	$.ajax({
		data: formData,
		url: form.attr('action'),
		type: form.attr('method'),
		contentType: false,
		processData: false,
		success: function(response) {
			$('#modal-creacion').modal('hide');
			listarEventos();
			if (response.success) {
				mostrarAlerta('success', response.mensaje);
			} else {
				mostrarAlerta('danger', response.mensaje);
			}
		},
		error: function(xhr) {
			mostrarAlerta('danger', 'Ocurrió un error inesperado. Intente nuevamente.');
		}
	});
}

// Función para editar un evento
function editar(id){
	let form = $('#form_edicion')[0];
	let formData = new FormData(form);
	$.ajax({
		url: 'editar_evento/' + id,
		type: 'post',
		data: formData,
		processData: false,
		contentType: false,
		success: function(response){
			$('#modal-edicion').modal('hide');
			listarEventos();
			if (response.success) {
				mostrarAlerta('success', response.mensaje);
			} else {
				mostrarAlerta('danger', response.mensaje);
			}
		},
		error: function(xhr){
			mostrarAlerta('danger', 'Ocurrió un error inesperado. Intente nuevamente.');
		}
	})
}

// Función para eliminar un evento
function eliminar(id){
	$.ajax({
		url: 'eliminar_evento/' + id,
		type: 'post',
		data: {
			csrfmiddlewaretoken: $("[name='csrfmiddlewaretoken']").val()
		},
		success: function(response){
			$('#modal-eliminacion').modal('hide');
			listarEventos();
			if (response.success) {
				mostrarAlerta('success', response.mensaje);
			} else {
				mostrarAlerta('danger', response.mensaje);
			}
		},
		error: function(xhr) {
			mostrarAlerta('danger', 'Ocurrió un error inesperado. Intente nuevamente.');
		}
	});
}

// Ejecutar al cargar la página
$(document).ready(function(){
	listarEventos();
});