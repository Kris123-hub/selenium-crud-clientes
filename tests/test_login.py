"""L-00: Pruebas del login (acceso protegido a la aplicación).

Cobertura por flujo: camino feliz (L-01), negativos (L-02, L-03),
límite de longitud de contraseña (L-04) y seguridad de sesión (L-05, L-06).
Cada prueba usa un navegador limpio (sin cookies de sesión).
"""

import pytest
from selenium.webdriver.common.by import By

from pages.login_page import LoginPage


@pytest.mark.login
def test_l01_login_correcto(login_page):
    """L-01: credenciales válidas redirigen a la vista de Clientes."""
    login_page.iniciar_sesion("admin", "admin123")
    url = login_page.esperar_url("index.php")
    assert "index.php" in url
    assert "login.php" not in url


@pytest.mark.login
def test_l02_clave_incorrecta(login_page):
    """L-02: una contraseña incorrecta muestra el error y permanece en login."""
    login_page.iniciar_sesion("admin", "clave-incorrecta")
    login_page.esperar_error("Usuario o contraseña incorrectos.")
    assert login_page.es_pagina_login()


@pytest.mark.login
def test_l03_usuario_inexistente(login_page):
    """L-03: un usuario inexistente se rechaza con el mismo error genérico."""
    login_page.iniciar_sesion("usuario-que-no-existe", "admin123")
    login_page.esperar_error("Usuario o contraseña incorrectos.")
    assert login_page.es_pagina_login()


@pytest.mark.login
def test_l04_password_de_200_caracteres(login_page):
    """L-04 (límite): 200 caracteres de contraseña se rechazan sin romper la app."""
    login_page.iniciar_sesion("admin", "x" * 200)
    login_page.esperar_error("Usuario o contraseña incorrectos.")
    assert login_page.es_pagina_login()


@pytest.mark.login
def test_l05_index_sin_sesion_redirige(driver, app_url):
    """L-05 (seguridad): abrir Clientes sin sesión redirige a login."""
    driver.get(app_url + "index.php")
    assert "login.php" in driver.current_url


@pytest.mark.login
def test_l06_cerrar_sesion(driver, app_url):
    """L-06: 'Cerrar sesión' destruye la sesión y bloquea de nuevo la app."""
    login = LoginPage(driver)
    login.abrir(app_url + "login.php")
    login.iniciar_sesion("admin", "admin123")
    login.esperar_url("index.php")

    driver.find_element(By.ID, "btn-logout").click()
    login.esperar_url("login.php")

    # Tras el logout, la vista de Clientes vuelve a pedir sesión.
    driver.get(app_url + "index.php")
    assert "login.php" in driver.current_url
