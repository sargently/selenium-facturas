"""HU-05: Eliminar factura y cerrar sesión / protección de rutas."""
from selenium.webdriver.common.by import By

from helpers import click_y_esperar, crear_factura, filas, login, mensajes


def test_hu05_eliminar_camino_feliz(driver, base_url):
    login(driver, base_url)
    crear_factura(driver, base_url, "F-400", "Cliente X", "50")
    click_y_esperar(driver, driver.find_element(By.CSS_SELECTOR, ".btn-eliminar"))
    assert "eliminada correctamente" in mensajes(driver, "ok")
    assert filas(driver) == []


def test_hu05_eliminar_negativo_sin_sesion_no_accede(driver, base_url):
    """Sin iniciar sesión, las rutas de facturas redirigen al login."""
    driver.get(f"{base_url}/facturas")
    assert "/login" in driver.current_url
    driver.get(f"{base_url}/facturas/nueva")
    assert "/login" in driver.current_url


def test_hu05_eliminar_limites_ultimo_registro_y_cierre_de_sesion(driver, base_url):
    login(driver, base_url)
    crear_factura(driver, base_url, "F-1", "A", "1")
    crear_factura(driver, base_url, "F-2", "B", "2")
    click_y_esperar(driver, driver.find_element(By.CSS_SELECTOR, "tr[data-numero='F-1'] .btn-eliminar"))
    assert len(filas(driver)) == 1
    click_y_esperar(driver, driver.find_element(By.CSS_SELECTOR, "tr[data-numero='F-2'] .btn-eliminar"))
    assert filas(driver) == []
    assert driver.find_element(By.ID, "sin-resultados").is_displayed()
    click_y_esperar(driver, driver.find_element(By.ID, "btn-logout"))
    assert "/login" in driver.current_url
