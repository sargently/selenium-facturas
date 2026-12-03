"""HU-01: Inicio de sesión."""
import pytest
from selenium.webdriver.common.by import By

from helpers import CLAVE, USUARIO, esperar_url, login, mensajes


def test_hu01_login_camino_feliz(driver, base_url):
    login(driver, base_url)
    esperar_url(driver, "/facturas")
    assert "Facturas" in driver.find_element(By.TAG_NAME, "h2").text


def test_hu01_login_negativo_clave_incorrecta(driver, base_url):
    login(driver, base_url, clave="incorrecta")
    assert "/login" in driver.current_url
    assert "incorrectos" in mensajes(driver, "error")


@pytest.mark.parametrize("usuario,clave", [("", ""), (USUARIO, ""), ("a" * 500, "b" * 500)],
                         ids=["ambos_vacios", "clave_vacia", "500_caracteres"])
def test_hu01_login_limites(driver, base_url, usuario, clave):
    """Límites: campos vacíos y entradas extremadamente largas nunca deben dar acceso."""
    login(driver, base_url, usuario, clave)
    assert "/login" in driver.current_url
    assert "incorrectos" in mensajes(driver, "error")
