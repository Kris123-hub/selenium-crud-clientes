"""Fixtures compartidas por todas las pruebas de Selenium."""

import uuid
from pathlib import Path

import pytest
import pytest_html
from selenium import webdriver
from selenium.webdriver.firefox import options as firefox_options

from pages.clientes_page import ClientesPage
from pages.login_page import LoginPage

# Credenciales de demostración (semilla en api/db/schema.sql de la app).
CREDENCIALES = {"usuario": "admin", "password": "admin123"}

# Registro de drivers activos: permite tomar capturas en el hook de informes
# aunque el driver no sea argumento directo del test.
_DRIVERS = {}


def pytest_addoption(parser):
    grupo = parser.getgroup("selenium", "Opciones de la suite de pruebas")
    grupo.addoption(
        "--app-url",
        default="http://localhost:8080/public/",
        help="URL base de la aplicación bajo prueba (por defecto: la app Docker local)",
    )
    grupo.addoption(
        "--headed",
        action="store_true",
        help="Mostrar el navegador durante la ejecución (útil para grabar el video)",
    )
    grupo.addoption(
        "--timeout",
        type=int,
        default=15,
        help="Tiempo máximo de espera (segundos) por condición explícita",
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Toma una captura al finalizar cada escenario y la adjunta al informe HTML."""
    outcome = yield
    report = outcome.get_result()

    capturar = report.when == "call" or (report.when == "setup" and report.failed)
    if not capturar:
        return

    driver = next(iter(_DRIVERS.values()), None)
    if driver is None:
        return
    try:
        carpeta = Path("reports") / "screenshots"
        carpeta.mkdir(parents=True, exist_ok=True)
        nombre = item.nodeid.replace("::", "_").replace("/", "_").replace(" ", "_")
        ruta = carpeta / f"{nombre}.png"
        driver.save_screenshot(str(ruta))
        item.user_properties.append(pytest_html.extras.image(str(ruta)))
    except Exception:
        pass


@pytest.fixture(scope="session")
def app_url(request):
    return request.config.getoption("--app-url")


@pytest.fixture()
def driver(request):
    """Arranca un Firefox (headless por defecto) y lo cierra al terminar."""
    opts = firefox_options.Options()
    if not request.config.getoption("--headed"):
        opts.add_argument("--headless")
    drv = webdriver.Firefox(options=opts)
    drv.implicitly_wait(2)
    _DRIVERS[id(drv)] = drv
    yield drv
    drv.quit()
    _DRIVERS.pop(id(drv), None)


@pytest.fixture()
def login_page(driver, app_url, request):
    """Abre la vista de login en un navegador limpio."""
    page = LoginPage(driver, timeout=request.config.getoption("--timeout"))
    page.abrir(app_url + "login.php")
    return page


@pytest.fixture()
def pagina(driver, app_url, request):
    """Inicia sesión con las credenciales demo y abre la vista de Clientes."""
    timeout = request.config.getoption("--timeout")

    login = LoginPage(driver, timeout=timeout)
    login.abrir(app_url + "login.php")
    login.iniciar_sesion(CREDENCIALES["usuario"], CREDENCIALES["password"])
    login.esperar_url("index.php")

    page = ClientesPage(driver, timeout=timeout)
    page.abrir(app_url + "index.php")
    return page


@pytest.fixture()
def datos_cliente_unicos():
    """Genera datos con sufijo aleatorio para no colisionar con registros existentes."""
    uid = uuid.uuid4().hex[:8]
    return {
        "nombre": f"Auto {uid}",
        "email": f"auto.{uid}@test.local",
        "telefono": "9995550001",
        "ciudad": "Ciudad Prueba",
    }
