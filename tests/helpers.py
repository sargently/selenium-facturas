"""Page helpers reutilizables."""
from selenium.webdriver.common.by import By
from selenium.common.exceptions import StaleElementReferenceException, WebDriverException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

USUARIO, CLAVE = "admin", "Admin123*"


def click_y_esperar(driver, elemento):
    """Hace clic y espera a que la página recargue (evita condiciones de carrera)."""
    elemento.click()

    def recargo(_):
        try:
            elemento.is_enabled()  # si el nodo ya no existe, la página se recargó
            return False
        except (StaleElementReferenceException, WebDriverException):
            return True

    WebDriverWait(driver, 10).until(recargo)
    WebDriverWait(driver, 10).until(lambda d: d.execute_script("return document.readyState") == "complete")


def login(driver, base_url, usuario=USUARIO, clave=CLAVE):
    driver.get(f"{base_url}/login")
    driver.find_element(By.ID, "usuario").send_keys(usuario)
    driver.find_element(By.ID, "clave").send_keys(clave)
    click_y_esperar(driver, driver.find_element(By.ID, "btn-login"))


def crear_factura(driver, base_url, numero, cliente, monto, estado="Pendiente"):
    driver.get(f"{base_url}/facturas/nueva")
    driver.find_element(By.ID, "numero").send_keys(numero)
    driver.find_element(By.ID, "cliente").send_keys(cliente)
    driver.find_element(By.ID, "monto").send_keys(str(monto))
    driver.find_element(By.ID, "estado").send_keys(estado)
    click_y_esperar(driver, driver.find_element(By.ID, "btn-guardar"))


def mensajes(driver, tipo):
    return " | ".join(e.text for e in driver.find_elements(By.CSS_SELECTOR, f"[data-msg='{tipo}']"))


def filas(driver):
    return driver.find_elements(By.CSS_SELECTOR, "#tabla-facturas tbody tr[data-numero]")


def esperar_url(driver, fragmento):
    WebDriverWait(driver, 5).until(EC.url_contains(fragmento))
