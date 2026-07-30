// Función para generar las filas de la tabla	
function generarFila(noticia) {
	const titulo = truncarTexto(noticia.titulo || '', 50);
	const descripcion = truncarTexto(noticia.descripcion || '', 50);
	const categoria = noticia.categoria || '';
	const fecha = noticia.fecha ? formatearFecha(noticia.fecha) : '<em>Sin fecha</em>';
	const imagen = noticia.imagen_url ? `<img src="${noticia.imagen_url}" class="imagen-tabla">` : '';

	return `
		<tr>
			<td>${titulo}</td>
			<td>${descripcion}</td>
			<td>${categoria}</td>
			<td data-order="${noticia.fecha}">${fecha}</td>
			<td>${imagen}</td>
			<td class="btns">
				<button class="btn btn-sm btn-accion btn-editar"
					onclick="abrirModalEdicion('editar_noticia/${noticia.pk}');">
					<i class="bi bi-pencil-square"></i>
				</button>
				<button class="btn btn-sm btn-accion btn-eliminar"
					onclick="abrirModalEliminacion('eliminar_noticia/${noticia.pk}');">
					<i class="bi bi-trash3"></i>
				</button>
			</td>
		</tr>
	`;
}

// Función para armar el DataTable y obtener las noticias
function listarNoticias(){
	$.ajax({
		url:"/listado_noticias_ajax",
		type:"get",
		dataType:"json",
		success:function(response){
			if($.fn.DataTable.isDataTable('#tabla_noticias')){
				$('#tabla_noticias').DataTable().destroy();
			}
			$('#tabla_noticias tbody').html("");
			response.forEach(function (noticia) {
				const fila = generarFila(noticia);
				$('#tabla_noticias tbody').append(fila);
			});
			$('#tabla_noticias').DataTable({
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
						targets: [1, 4,5],
						orderable: false
					},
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

// Función para cargar una noticia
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
			listarNoticias();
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

// Función para editar una noticia
function editar(id){
	let form = $('#form_edicion')[0];
	let formData = new FormData(form);
	$.ajax({
		url: 'editar_noticia/' + id,
		type: 'post',
		data: formData,
		processData: false,
		contentType: false,
		success: function(response){
			$('#modal-edicion').modal('hide');
			listarNoticias();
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

// Función para eliminar una noticia
function eliminar(id){
	$.ajax({
		url: 'eliminar_noticia/' + id,
		type: 'post',
		data: {
			csrfmiddlewaretoken: $("[name='csrfmiddlewaretoken']").val()
		},
		success: function(response){
			$('#modal-eliminacion').modal('hide');
			listarNoticias();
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
	listarNoticias();
});