"""P-00: Pruebas de carga y estructura de la página de Clientes.

Verifican que la vista se carga correctamente, que su estructura es la
esperada y que los datos semilla (Read sobre la base de datos) aparecen
en la tabla.
"""

import pytest
from selenium.webdriver.common.by import By

# Clientes que schema.sql inserta en la base de datos al crearla.
DATOS_SEMILLA = {
    "Ana Torres": ("ana.torres@example.com", "3115550101", "Lima"),
    "Carlos Ruiz": ("carlos.ruiz@example.com", "3205550102", "Arequipa"),
    "María Fernández": ("maria.fernandez@example.com", "3335550103", "Cusco"),
}


@pytest.mark.pagina
def test_p001_titulo_pagina(pagina):
    """El documento debe cargarse con el título 'Clientes CRUD'."""
    assert pagina.titulo_pagina() == "Clientes CRUD"


@pytest.mark.pagina
def test_p002_encabezado_visible(pagina):
    """El encabezado H1 debe mostrar 'Clientes'."""
    assert pagina.texto_encabezado() == "Clientes"


@pytest.mark.pagina
def test_p003_formulario_completo(pagina):
    """El formulario debe tener sus 4 campos y el botón de creación."""
    for campo in ("nombre", "email", "telefono", "ciudad"):
        assert pagina.valor_campo(campo) == "", f"El campo '{campo}' no está presente o no está vacío"
    assert pagina.titulo_formulario() == "Nuevo cliente"
    assert pagina.texto_boton_guardar() == "Crear cliente"
    assert not pagina.boton_cancelar_visible()


@pytest.mark.pagina
@pytest.mark.parametrize(
    "nombre,email,telefono,ciudad",
    [(nombre, *resto) for nombre, resto in sorted(DATOS_SEMILLA.items())],
)
def test_p004_datos_semilla_en_tabla(pagina, nombre, email, telefono, ciudad):
    """Los clientes semilla deben figurar en la tabla con todos sus datos (Read)."""
    fila = pagina.fila_por_nombre(nombre)
    celdas = pagina.celdas(fila)
    assert celdas[1] == nombre
    assert celdas[2] == email
    assert celdas[3] == telefono
    assert celdas[4] == ciudad
    assert celdas[0].isdigit(), "La columna ID debe contener un número"
    assert celdas[5], "La columna 'Registrado' no debe estar vacía"


@pytest.mark.pagina
def test_p005_botones_accion_por_fila(pagina):
    """Cada fila debe ofrecer los botones 'Editar' y 'Eliminar'."""
    for fila in pagina.filas():
        botones = [b.text for b in fila.find_elements(By.TAG_NAME, "button")]
        assert "Editar" in botones, f"Fila sin botón 'Editar': {pagina.celdas(fila)}"
        assert "Eliminar" in botones, f"Fila sin botón 'Eliminar': {pagina.celdas(fila)}"
