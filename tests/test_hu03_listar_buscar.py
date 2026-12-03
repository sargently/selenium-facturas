"""HU-03: Listar y buscar facturas."""
from selenium.webdriver.common.by import By

from helpers import click_y_esperar, crear_factura, filas, login


def _sembrar(driver, base_url):
    login(driver, base_url)
    crear_factura(driver, base_url, "F-100", "Alcaldía Santo Domingo", "500")
    crear_factura(driver, base_url, "F-200", "Ministerio de Salud", "900")


def _buscar(driver, base_url, texto):
    driver.get(f"{base_url}/facturas")
    campo = driver.find_element(By.ID, "buscar")
    campo.clear()
    campo.send_keys(texto)
    click_y_esperar(driver, driver.find_element(By.ID, "btn-buscar"))


def test_hu03_buscar_camino_feliz(driver, base_url):
    _sembrar(driver, base_url)
    _buscar(driver, base_url, "Salud")
    assert [f.get_attribute("data-numero") for f in filas(driver)] == ["F-200"]


def test_hu03_buscar_negativo_sin_resultados(driver, base_url):
    _sembrar(driver, base_url)
    _buscar(driver, base_url, "NoExiste999")
    assert filas(driver) == []
    assert "No hay facturas" in driver.find_element(By.ID, "sin-resultados").text


def test_hu03_buscar_limites_vacio_y_caracteres_especiales(driver, base_url):
    _sembrar(driver, base_url)
    _buscar(driver, base_url, "")  # vacío -> lista todo
    assert len(filas(driver)) == 2
    _buscar(driver, base_url, "'; DROP TABLE facturas;--")  # no debe romper ni borrar nada
    assert filas(driver) == []
    _buscar(driver, base_url, "")
    assert len(filas(driver)) == 2
