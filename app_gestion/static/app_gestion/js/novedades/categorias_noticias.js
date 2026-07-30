// Función para generar las filas de la tabla
function generarFila(categoria) {
	const descripcion = categoria.descripcion;
	const color = categoria.color;

	return `
		<tr>
			<td>${descripcion}</td>
			<td>${color}</td>
			<td class="btns">
				<button class="btn btn-sm btn-accion btn-editar"
					onclick="abrirModalEdicion('editar_categoria_noticia/${categoria.pk}');">
					<i class="bi bi-pencil-square"></i>
				</button>
				<button class="btn btn-sm btn-accion btn-eliminar"
					onclick="abrirModalEliminacion('eliminar_categoria_noticia/${categoria.pk}');">
					<i class="bi bi-trash3"></i>
				</button>
			</td>
		</tr>
	`;
}

// Función para armar el DataTable y obtener las categorias de las noticias
function listarCategoriasNoticias(){
	$.ajax({
		url:"/listado_categorias_noticias_ajax",
		type:"get",
		dataType:"json",
		success:function(response){
			if($.fn.DataTable.isDataTable('#tabla_categorias_noticias')){
				$('#tabla_categorias_noticias').DataTable().destroy();
			}
			$('#tabla_categorias_noticias tbody').html("");
			response.forEach(function (categoria) {
				const fila = generarFila(categoria);
				$('#tabla_categorias_noticias tbody').append(fila);
			});
			$('#tabla_categorias_noticias').DataTable({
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
				columnDefs: [
					{
						targets: [1,2],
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

// Función para cargar una categoria de noticia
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
			listarCategoriasNoticias();
			if (response.success) {
				mostrarAlerta('success', response.mensaje);
			} else {
				mostrarAlerta('danger', response.mensaje);
			}
		},
		error: function(error) {
			mostrarAlerta('danger', 'Ocurrió un error inesperado. Intente nuevamente.');
		}
	});
}

// Función para editar una categoria de noticia
function editar(id){
	let form = $('#form_edicion')[0];
	let formData = new FormData(form);
	$.ajax({
		url: 'editar_categoria_noticia/' + id,
		type: 'post',
		data: formData,
		processData: false,
		contentType: false,
		success: function(response){
			$('#modal-edicion').modal('hide');
			listarCategoriasNoticias();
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

// Función para eliminar una categoria de noticia
function eliminar(id){
	$.ajax({
		url: 'eliminar_categoria_noticia/' + id,
		type: 'post',
		data: {
			csrfmiddlewaretoken: $("[name='csrfmiddlewaretoken']").val()
		},
		success: function(response){
			$('#modal-eliminacion').modal('hide');
			listarCategoriasNoticias();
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
	// Función definida anteriormente para cargar los datos y mostrarlos en una tabla
	listarCategoriasNoticias();
});

