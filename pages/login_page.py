"""Page Object de la vista de login (public/login.php).

Encapsula localizadores e interacciones con el formulario de acceso, de modo
que las pruebas no dependan de detalles de HTML.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginPage:
    """Interacción con la vista de login (http://.../public/login.php)."""

    CAMPO_USUARIO = (By.ID, "usuario")
    CAMPO_PASSWORD = (By.ID, "password")
    BTN_LOGIN = (By.ID, "btn-login")
    ERRORES = (By.ID, "login-errores")

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    # ------------------------------------------------------------------ #
    # Navegación
    # ------------------------------------------------------------------ #
    def abrir(self, url):
        """Navega a la vista de login y espera a que el formulario esté listo."""
        self.driver.get(url)
        self.wait.until(EC.visibility_of_element_located(self.CAMPO_USUARIO))

    def esperar_url(self, fragmento):
        """Espera a que la URL actual contenga `fragmento` y la devuelve."""
        self.wait.until(lambda drv: fragmento in drv.current_url)
        return self.driver.current_url

    def es_pagina_login(self):
        return "login.php" in self.driver.current_url

    # ------------------------------------------------------------------ #
    # Formulario
    # ------------------------------------------------------------------ #
    def iniciar_sesion(self, usuario, password):
        """Rellena las credenciales y envía el formulario."""
        self.driver.find_element(*self.CAMPO_USUARIO).send_keys(usuario)
        self.driver.find_element(*self.CAMPO_PASSWORD).send_keys(password)
        self.driver.find_element(*self.BTN_LOGIN).click()

    # ------------------------------------------------------------------ #
    # Mensajes de error
    # ------------------------------------------------------------------ #
    def texto_errores(self):
        return self.driver.find_element(*self.ERRORES).text

    def esperar_error(self, texto):
        """Espera a que el bloque de errores contenga `texto` y lo devuelve."""
        self.wait.until(EC.text_to_be_present_in_element(self.ERRORES, texto))
        return self.driver.find_element(*self.ERRORES).text
