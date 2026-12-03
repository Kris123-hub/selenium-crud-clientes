"""B-00: Pruebas de límites (boundary) del formulario de Clientes.

Los límites los fijan los atributos `maxlength` del HTML y la validación
local de app.js:

  * nombre:   máximo 100 caracteres (lo excedente se trunca al escribir)
  * email:    máximo 150 caracteres (lo excedente se trunca al escribir);
              además el servidor exige ≤ 64 caracteres en la parte local
              (RFC 5321), así que el email válido más largo es de 69
  * telefono: máximo 20 caracteres  (lo excedente se trunca al escribir)
  * ciudad:   máximo 100 caracteres (lo excedente se trunca al escribir)
"""

import pytest


@pytest.fixture(autouse=True)
def _limpiar_filas_de_prueba(pagina, datos_cliente_unicos):
    """Elimina los clientes que estos tests pueden haber creado."""
    yield
    for nombre in ("A" * 100, datos_cliente_unicos["nombre"]):
        if pagina.fila_existe(nombre):
            pagina.eliminar_por_nombre(nombre, aceptar=True)
            pagina.esperar_fila_desaparece(nombre)


@pytest.mark.limites
def test_b01_nombre_de_100_caracteres_se_crea(pagina, datos_cliente_unicos):
    """B-01: el límite exacto (100 caracteres) se acepta y persiste."""
    nombre = "A" * 100
    pagina.llenar_formulario(
        nombre=nombre,
        email=datos_cliente_unicos["email"],
        telefono=datos_cliente_unicos["telefono"],
        ciudad=datos_cliente_unicos["ciudad"],
    )
    pagina.guardar()
    pagina.esperar_mensaje("Cliente creado correctamente.")
    assert pagina.fila_existe(nombre)


@pytest.mark.limites
def test_b02_nombre_excede_limite_y_se_trunca(pagina):
    """B-02: al teclear 150 caracteres, el campo se trunca a 100."""
    pagina.llenar_formulario(nombre="A" * 150)
    assert pagina.valor_campo("nombre") == "A" * 100


@pytest.mark.limites
def test_b03_telefono_de_20_caracteres_se_crea(pagina, datos_cliente_unicos):
    """B-03: el límite exacto de teléfono (20 caracteres) se acepta y persiste."""
    datos = dict(datos_cliente_unicos)
    datos["telefono"] = "9" * 20
    pagina.llenar_formulario(**datos)
    pagina.guardar()
    pagina.esperar_mensaje("Cliente creado correctamente.")
    pagina.esperar_celda(datos["nombre"], "telefono", "9" * 20)


@pytest.mark.limites
def test_b04_email_de_6_caracteres_se_crea(pagina, datos_cliente_unicos):
    """B-04: el email válido más corto (6 caracteres) se acepta y persiste."""
    datos = dict(datos_cliente_unicos)
    datos["email"] = "a@b.co"
    pagina.llenar_formulario(**datos)
    pagina.guardar()
    pagina.esperar_mensaje("Cliente creado correctamente.")
    pagina.esperar_celda(datos["nombre"], "email", "a@b.co")


@pytest.mark.limites
def test_b05_email_mas_largo_valido_se_crea(pagina, datos_cliente_unicos):
    """B-05: el email válido más largo que acepta el servidor (64 de local + '@b.co' = 69) se crea."""
    datos = dict(datos_cliente_unicos)
    datos["email"] = "a" * 64 + "@b.co"
    pagina.llenar_formulario(**datos)
    pagina.guardar()
    pagina.esperar_mensaje("Cliente creado correctamente.")
    pagina.esperar_celda(datos["nombre"], "email", datos["email"])


@pytest.mark.limites
def test_b06_email_excede_limite_y_es_invalido(pagina):
    """B-06: al teclear 200 se trunca a 150 y, al superar los 64 de local, se rechaza."""
    pagina.llenar_formulario(email="a" * 200)
    assert pagina.valor_campo("email") == "a" * 150
    pagina.guardar()
    assert pagina.error_campo("email") == "El email no es válido."
