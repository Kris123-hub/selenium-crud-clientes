"""V-00: Pruebas de validación del formulario de Clientes.

La app valida en el cliente antes de llamar a la API: los mensajes que se
comprueban aquí son los de validación local (no se crean registros).
"""

import pytest


@pytest.mark.validacion
def test_v01_formulario_vacio(pagina):
    """Enviar el formulario vacío debe marcar nombre y email como obligatorios."""
    pagina.guardar()
    assert pagina.error_campo("nombre") == "El nombre es obligatorio."
    assert pagina.error_campo("email") == "El email es obligatorio."
    # La validación local no toca el mensaje del formulario (ese es solo del servidor).
    assert pagina.driver.find_element(*pagina.MENSAJE).text == ""


@pytest.mark.validacion
def test_v02_email_invalido(pagina):
    """Un email con formato incorrecto debe mostrar el error de formato."""
    pagina.llenar_formulario(nombre="Cliente Validación", email="no-es-un-email")
    pagina.guardar()
    assert pagina.error_campo("email") == "El email no es válido."
    assert pagina.error_campo("nombre") == ""


@pytest.mark.validacion
def test_v03_solo_email_falta(pagina):
    """Faltando solo el email, únicamente ese campo debe marcarse como error."""
    pagina.llenar_formulario(nombre="Cliente Solo Nombre", telefono="123")
    pagina.guardar()
    assert pagina.error_campo("email") == "El email es obligatorio."
    assert pagina.error_campo("nombre") == ""
    assert pagina.error_campo("telefono") == ""


@pytest.mark.validacion
def test_v04_email_solo_arroba(pagina):
    """Un email con solo el dominio debe rechazarse."""
    pagina.llenar_formulario(nombre="Cliente Validación", email="correo@")
    pagina.guardar()
    assert pagina.error_campo("email") == "El email no es válido."


@pytest.mark.validacion
def test_v05_errores_se_limpian_al_editar(pagina, datos_cliente_unicos):
    """Al entrar en modo edición los errores previos deben desaparecer."""
    pagina.guardar()  # genera errores de validación
    assert pagina.error_campo("nombre") != ""

    # Necesitamos una fila existente: usamos la primera de la tabla.
    primera = pagina.filas()[0]
    nombre_fila = pagina.celda(primera, "nombre")
    pagina.editar_por_nombre(nombre_fila)
    assert pagina.error_campo("nombre") == ""
    assert pagina.error_campo("email") == ""
