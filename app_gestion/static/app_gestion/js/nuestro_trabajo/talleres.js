// Función para generar las filas de la tabla
function generarFila(taller) {
	const titulo = truncarTexto(taller.titulo || '', 50);
	const descripcion = truncarTexto(taller.descripcion || '', 50);
	const imagen = taller.imagen_url ? `<img src="${taller.imagen_url}" class="imagen-tabla">` : '';

	return `
		<tr>
			<td>${titulo}</td>
			<td>${descripcion}</td>
			<td>${imagen}</td>
			<td class="btns">
				<button class="btn btn-sm btn-accion btn-editar"
					onclick="abrirModalEdicion('editar_taller/${taller.pk}');">
					<i class="bi bi-pencil-square"></i>
				</button>
				<button class="btn btn-sm btn-accion btn-eliminar"
					onclick="abrirModalEliminacion('eliminar_taller/${taller.pk}');">
					<i class="bi bi-trash3"></i>
				</button>
			</td>
		</tr>
	`;
}

// Función para armar el DataTable y obtener las áreas
function listarTalleres(){
	$.ajax({
		url:"/listado_talleres_ajax",
		type:"get",
		dataType:"json",
		success:function(response){
			if($.fn.DataTable.isDataTable('#tabla_talleres')){
				$('#tabla_talleres').DataTable().destroy();
			}
			$('#tabla_talleres tbody').html("");
			response.forEach(function (talleres) {
				const fila = generarFila(talleres);
				$('#tabla_talleres tbody').append(fila);
			});
			$('#tabla_talleres').DataTable({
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
			listarTalleres();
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
		url: 'editar_taller/' + id,
		type: 'post',
		data: formData,
		processData: false,
		contentType: false,
		success: function(response){
			$('#modal-edicion').modal('hide');
			listarTalleres();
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
		url: 'eliminar_taller/' + id,
		type: 'post',
		data: {
			csrfmiddlewaretoken: $("[name='csrfmiddlewaretoken']").val()
		},
		success: function(response){
			$('#modal-eliminacion').modal('hide');
			listarTalleres();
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
	listarTalleres();
});