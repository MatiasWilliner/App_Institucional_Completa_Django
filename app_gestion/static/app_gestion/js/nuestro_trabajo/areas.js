// Función para generar las filas de la tabla
function generarFila(area) {
	const nombre = truncarTexto(area.nombre || '', 50);
	const descripcion = truncarTexto(area.descripcion || '', 50);
	const imagen = area.imagen_url ? `<img src="${area.imagen_url}" class="imagen-tabla">` : '';

	return `
		<tr>
			<td>${nombre}</td>
			<td>${descripcion}</td>
			<td>${imagen}</td>
			<td class="btns">
				<button class="btn btn-sm btn-accion btn-editar"
					onclick="abrirModalEdicion('editar_area/${area.pk}');">
					<i class="bi bi-pencil-square"></i>
				</button>
				<button class="btn btn-sm btn-accion btn-eliminar"
					onclick="abrirModalEliminacion('eliminar_area/${area.pk}');">
					<i class="bi bi-trash3"></i>
				</button>
			</td>
		</tr>
	`;
}

// Función para armar el DataTable y obtener las áreas
function listarAreas(){
	$.ajax({
		url:"/listado_areas_ajax",
		type:"get",
		dataType:"json",
		success:function(response){
			if($.fn.DataTable.isDataTable('#tabla_areas')){
				$('#tabla_areas').DataTable().destroy();
			}
			$('#tabla_areas tbody').html("");
			response.forEach(function (areas) {
				const fila = generarFila(areas);
				$('#tabla_areas tbody').append(fila);
			});
			$('#tabla_areas').DataTable({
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
						targets: [1,2,3],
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

// Función para cargar un área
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
			listarAreas();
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

// Función para editar un área
function editar(id){
	let form = $('#form_edicion')[0];
	let formData = new FormData(form);
	$.ajax({
		url: 'editar_area/' + id,
		type: 'post',
		data: formData,
		processData: false,
		contentType: false,
		success: function(response){
			$('#modal-edicion').modal('hide');
			listarAreas();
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

// Función para eliminar un área
function eliminar(id){
	$.ajax({
		url: 'eliminar_area/' + id,
		type: 'post',
		data: {
			csrfmiddlewaretoken: $("[name='csrfmiddlewaretoken']").val()
		},
		success: function(response){
			$('#modal-eliminacion').modal('hide');
			listarAreas();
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
	listarAreas();
});