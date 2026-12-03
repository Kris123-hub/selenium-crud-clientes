"""CRUD: Pruebas de Crear, Leer, Actualizar y Eliminar sobre la vista de Clientes.

Cada prueba trabaja con un cliente único (sufijo aleatorio) para no
interferir entre sí y se limpia al terminar.
"""

import pytest


def _crear_cliente(pagina, datos):
    """Ejecuta la operación Create y espera la confirmación de la app."""
    pagina.llenar_formulario(**datos)
    pagina.guardar()
    pagina.esperar_mensaje("Cliente creado correctamente.")
    return pagina.fila_por_nombre(datos["nombre"])


def _eliminar_cliente(pagina, datos):
    """Ejecuta la operación Delete (aceptando el diálogo) y espera su fin."""
    fila = pagina.fila_por_nombre(datos["nombre"])
    cliente_id = pagina.celda(fila, "id")
    pagina.eliminar_por_nombre(datos["nombre"], aceptar=True)
    pagina.esperar_mensaje(f"Cliente #{cliente_id} eliminado.")
    pagina.esperar_fila_desaparece(datos["nombre"])


@pytest.fixture(autouse=True)
def _limpiar_clientes_de_prueba(pagina, datos_cliente_unicos):
    """Elimina el cliente creado por la prueba, ocurra lo que ocurra."""
    yield
    if pagina.fila_existe(datos_cliente_unicos["nombre"]):
        pagina.eliminar_por_nombre(datos_cliente_unicos["nombre"], aceptar=True)
        pagina.esperar_fila_desaparece(datos_cliente_unicos["nombre"])


@pytest.mark.crud
def test_c01_creacion_cliente(pagina, datos_cliente_unicos):
    """Create: un cliente válido debe crearse y aparecer en la tabla."""
    fila = _crear_cliente(pagina, datos_cliente_unicos)
    assert pagina.fila_existe(datos_cliente_unicos["nombre"])
    assert pagina.celda(fila, "email") == datos_cliente_unicos["email"]


@pytest.mark.crud
def test_r01_lectura_datos_creados(pagina, datos_cliente_unicos):
    """Read: la tabla debe mostrar todos los datos del cliente creado."""
    fila = _crear_cliente(pagina, datos_cliente_unicos)
    celdas = pagina.celdas(fila)
    assert celdas[1] == datos_cliente_unicos["nombre"]
    assert celdas[2] == datos_cliente_unicos["email"]
    assert celdas[3] == datos_cliente_unicos["telefono"]
    assert celdas[4] == datos_cliente_unicos["ciudad"]
    assert celdas[0].isdigit()
    assert celdas[5], "La fecha de registro no debe estar vacía"


@pytest.mark.crud
def test_u01_actualizacion_cliente(pagina, datos_cliente_unicos):
    """Update: editar un cliente y guardar debe reflejarse en la tabla."""
    _crear_cliente(pagina, datos_cliente_unicos)

    nombre_nuevo = datos_cliente_unicos["nombre"] + " (editado)"
    pagina.editar_por_nombre(datos_cliente_unicos["nombre"])
    pagina.llenar_formulario(nombre=nombre_nuevo, ciudad="Nueva Ciudad")
    pagina.guardar()
    pagina.esperar_mensaje("Cliente actualizado.")
    pagina.esperar_fila_desaparece(datos_cliente_unicos["nombre"])
    pagina.esperar_celda(nombre_nuevo, "ciudad", "Nueva Ciudad")
    assert pagina.fila_existe(nombre_nuevo)

    # Deja el nombre actualizado para el fixture de limpieza.
    datos_cliente_unicos["nombre"] = nombre_nuevo


@pytest.mark.crud
def test_u02_modo_edicion_carga_formulario(pagina, datos_cliente_unicos):
    """Update: 'Editar' debe rellener el form y cambiar títulos y botones."""
    _crear_cliente(pagina, datos_cliente_unicos)
    fila = pagina.fila_por_nombre(datos_cliente_unicos["nombre"])
    cliente_id = pagina.celda(fila, "id")

    pagina.editar_por_nombre(datos_cliente_unicos["nombre"])
    assert pagina.titulo_formulario() == f"Editando cliente #{cliente_id}"
    assert pagina.texto_boton_guardar() == "Guardar cambios"
    assert pagina.boton_cancelar_visible()
    assert pagina.valor_campo("nombre") == datos_cliente_unicos["nombre"]
    assert pagina.valor_campo("email") == datos_cliente_unicos["email"]
    assert pagina.valor_campo("telefono") == datos_cliente_unicos["telefono"]
    assert pagina.valor_campo("ciudad") == datos_cliente_unicos["ciudad"]


@pytest.mark.crud
def test_u03_cancelar_edicion(pagina, datos_cliente_unicos):
    """Update: 'Cancelar' debe restaurar el formulario sin guardar cambios."""
    _crear_cliente(pagina, datos_cliente_unicos)
    pagina.editar_por_nombre(datos_cliente_unicos["nombre"])
    pagina.llenar_formulario(ciudad="Ciudad que no se guarda")
    pagina.cancelar()
    assert pagina.titulo_formulario() == "Nuevo cliente"
    assert pagina.texto_boton_guardar() == "Crear cliente"
    assert not pagina.boton_cancelar_visible()
    assert pagina.valor_campo("nombre") == ""
    assert pagina.valor_campo("ciudad") == ""


@pytest.mark.crud
def test_d01_eliminar_cliente(pagina, datos_cliente_unicos):
    """Delete: aceptar el diálogo debe eliminar el cliente de la tabla."""
    _crear_cliente(pagina, datos_cliente_unicos)
    _eliminar_cliente(pagina, datos_cliente_unicos)
    assert not pagina.fila_existe(datos_cliente_unicos["nombre"])


@pytest.mark.crud
def test_d02_descartar_eliminar(pagina, datos_cliente_unicos):
    """Delete: descartar el diálogo debe conservar el cliente."""
    _crear_cliente(pagina, datos_cliente_unicos)
    pagina.eliminar_por_nombre(datos_cliente_unicos["nombre"], aceptar=False)
    assert pagina.fila_existe(datos_cliente_unicos["nombre"])
    fila = pagina.fila_por_nombre(datos_cliente_unicos["nombre"])
    assert pagina.celda(fila, "email") == datos_cliente_unicos["email"]


@pytest.mark.crud
def test_f01_flujo_completo_crud(pagina, datos_cliente_unicos):
    """Flujo completo: Crear -> Leer -> Actualizar -> Leer -> Eliminar -> Leer.

    Recorre las cuatro operaciones en orden natural para demostrar el ciclo
    completo de vida de un registro.
    """
    datos = dict(datos_cliente_unicos)

    # 1. CREATE
    fila = _crear_cliente(pagina, datos)
    assert pagina.celda(fila, "nombre") == datos["nombre"]

    # 2. READ
    celdas = pagina.celdas(pagina.fila_por_nombre(datos["nombre"]))
    assert celdas[2] == datos["email"] and celdas[4] == datos["ciudad"]

    # 3. UPDATE
    nombre_editado = datos["nombre"] + "-v2"
    pagina.editar_por_nombre(datos["nombre"])
    pagina.llenar_formulario(nombre=nombre_editado)
    pagina.guardar()
    pagina.esperar_mensaje("Cliente actualizado.")

    # 4. READ (tras la actualización)
    assert not pagina.fila_existe(datos["nombre"])
    assert pagina.celda(pagina.fila_por_nombre(nombre_editado), "email") == datos["email"]

    # 5. DELETE
    datos_cliente_unicos["nombre"] = nombre_editado  # para el fixture de limpieza
    _eliminar_cliente(pagina, dict(datos, nombre=nombre_editado))

    # 6. READ (tras la eliminación)
    assert not pagina.fila_existe(nombre_editado)
