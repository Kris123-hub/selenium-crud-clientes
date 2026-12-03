"""Page Object de la vista de Clientes.

Encapsula todos los localizadores y las interacciones con la interfaz del
CRUD de clientes, de modo que las pruebas de alto nivel no dependan de
detalles de HTML.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Posición de cada columna dentro de las filas de la tabla de clientes.
COLUMNAS = {
    "id": 0,
    "nombre": 1,
    "email": 2,
    "telefono": 3,
    "ciudad": 4,
    "registrado": 5,
    "acciones": 6,
}


class ClientesPage:
    """Interacción con la vista de Clientes (http://.../public/index.html)."""

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    # ------------------------------------------------------------------ #
    # Localizadores
    # ------------------------------------------------------------------ #
    ENCABEZADO = (By.TAG_NAME, "h1")
    TITULO_FORM = (By.ID, "titulo-form")
    CAMPOS = {
        "nombre": (By.ID, "nombre"),
        "email": (By.ID, "email"),
        "telefono": (By.ID, "telefono"),
        "ciudad": (By.ID, "ciudad"),
    }
    ERRORES = {
        "nombre": (By.ID, "err-nombre"),
        "email": (By.ID, "err-email"),
        "telefono": (By.ID, "err-telefono"),
        "ciudad": (By.ID, "err-ciudad"),
    }
    BTN_GUARDAR = (By.ID, "btn-guardar")
    BTN_CANCELAR = (By.ID, "btn-cancelar")
    MENSAJE = (By.ID, "form-mensaje")
    FILA = (By.CSS_SELECTOR, "#tabla-clientes tbody tr")

    # ------------------------------------------------------------------ #
    # Navegación
    # ------------------------------------------------------------------ #
    def abrir(self, url):
        """Navega a la vista de clientes y espera a que esté lista."""
        self.driver.get(url)
        self.wait.until(EC.visibility_of_element_located(self.TITULO_FORM))
        self.wait.until(EC.presence_of_element_located(self.FILA))

    def titulo_pagina(self):
        return self.driver.title

    def texto_encabezado(self):
        return self.driver.find_element(*self.ENCABEZADO).text

    # ------------------------------------------------------------------ #
    # Formulario
    # ------------------------------------------------------------------ #
    def llenar_formulario(self, nombre=None, email=None, telefono=None, ciudad=None):
        """Rellena los campos indicados (los omitidos quedan vacíos)."""
        valores = {"nombre": nombre, "email": email, "telefono": telefono, "ciudad": ciudad}
        for campo, valor in valores.items():
            if valor is not None:
                campo_el = self.driver.find_element(*self.CAMPOS[campo])
                campo_el.clear()  # send_keys añadiría al valor existente en modo edición
                campo_el.send_keys(valor)

    def guardar(self):
        self.driver.find_element(*self.BTN_GUARDAR).click()

    def cancelar(self):
        self.driver.find_element(*self.BTN_CANCELAR).click()

    def titulo_formulario(self):
        return self.driver.find_element(*self.TITULO_FORM).text

    def texto_boton_guardar(self):
        return self.driver.find_element(*self.BTN_GUARDAR).text

    def boton_cancelar_visible(self):
        return self.driver.find_element(*self.BTN_CANCELAR).is_displayed()

    def valor_campo(self, campo):
        return self.driver.find_element(*self.CAMPOS[campo]).get_attribute("value")

    # ------------------------------------------------------------------ #
    # Mensajes y errores
    # ------------------------------------------------------------------ #
    def esperar_mensaje(self, texto):
        """Espera a que el estado del formulario muestre `texto`."""
        self.wait.until(EC.text_to_be_present_in_element(self.MENSAJE, texto))
        return self.driver.find_element(*self.MENSAJE).text

    def error_campo(self, campo):
        return self.driver.find_element(*self.ERRORES[campo]).text

    # ------------------------------------------------------------------ #
    # Tabla de clientes
    # ------------------------------------------------------------------ #
    def _xpath_fila(self, nombre):
        return f"//tr[td[2] = '{nombre}']"

    def filas(self):
        return self.driver.find_elements(*self.FILA)

    def fila_por_nombre(self, nombre):
        """Espera y devuelve la fila cuya celda 'Nombre' coincida con `nombre`."""
        xpath = self._xpath_fila(nombre)
        self.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
        return self.driver.find_element(By.XPATH, xpath)

    def fila_existe(self, nombre):
        return bool(self.driver.find_elements(By.XPATH, self._xpath_fila(nombre)))

    def celdas(self, fila):
        return [td.text for td in fila.find_elements(By.TAG_NAME, "td")]

    def celda(self, fila, campo):
        return self.celdas(fila)[COLUMNAS[campo]]

    def esperar_fila_desaparece(self, nombre):
        """Espera a que la fila indicada ya no exista en la tabla."""
        xpath = self._xpath_fila(nombre)
        self.wait.until(lambda d: not d.find_elements(By.XPATH, xpath))

    def esperar_celda(self, nombre, campo, texto_esperado):
        """Espera a que la celda `campo` de la fila `nombre` muestre `texto_esperado`."""
        col = COLUMNAS[campo] + 1
        xpath = f"//tr[td[2] = '{nombre}']/td[{col}]"
        self.wait.until(
            lambda d: d.find_element(By.XPATH, xpath).text == texto_esperado
        )

    def numero_filas(self):
        return len(self.filas())

    # ------------------------------------------------------------------ #
    # Acciones por fila
    # ------------------------------------------------------------------ #
    def editar_por_nombre(self, nombre):
        """Clica en 'Editar' de la fila indicada y espera a que el form se rellene."""
        btn = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, f"{self._xpath_fila(nombre)}//button[contains(text(), 'Editar')]")
            )
        )
        btn.click()
        # Un <input> no expone su valor en .text: se comprueba el atributo value.
        self.wait.until(
            lambda d: d.find_element(*self.CAMPOS["nombre"]).get_attribute("value") == nombre
        )

    def eliminar_por_nombre(self, nombre, aceptar=True):
        """Clica en 'Eliminar' de la fila indicada y acepta/descarta el diálogo."""
        btn = self.wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, f"{self._xpath_fila(nombre)}//button[contains(text(), 'Eliminar')]")
            )
        )
        btn.click()
        alert = self.wait.until(EC.alert_is_present())
        if aceptar:
            alert.accept()
        else:
            alert.dismiss()
