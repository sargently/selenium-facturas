"""HU-02: Crear factura."""
import pytest
from selenium.webdriver.common.by import By

from helpers import crear_factura, filas, login, mensajes


def test_hu02_crear_camino_feliz(driver, base_url):
    login(driver, base_url)
    crear_factura(driver, base_url, "F-0001", "Ministerio de Obras Públicas", "15000.50")
    assert "creada correctamente" in mensajes(driver, "ok")
    assert [f.get_attribute("data-numero") for f in filas(driver)] == ["F-0001"]


def test_hu02_crear_negativo_campos_vacios(driver, base_url):
    login(driver, base_url)
    crear_factura(driver, base_url, "", "", "")
    err = mensajes(driver, "error")
    assert "número de factura es obligatorio" in err
    assert "cliente es obligatorio" in err
    assert "monto debe ser un número válido" in err


def test_hu02_crear_negativo_numero_duplicado(driver, base_url):
    login(driver, base_url)
    crear_factura(driver, base_url, "F-0001", "Cliente A", "100")
    crear_factura(driver, base_url, "F-0001", "Cliente B", "200")
    assert "Ya existe una factura con ese número" in mensajes(driver, "error")


@pytest.mark.parametrize(
    "monto,debe_crear",
    [("0.01", True), ("999999999.99", True), ("0", False), ("-5", False), ("1000000000", False), ("abc", False)],
)
def test_hu02_crear_limites_monto(driver, base_url, monto, debe_crear):
    login(driver, base_url)
    crear_factura(driver, base_url, "F-LIM", "Cliente", monto)
    if debe_crear:
        assert "creada correctamente" in mensajes(driver, "ok")
    else:
        assert mensajes(driver, "error") != ""
        assert driver.find_elements(By.ID, "form-factura")  # sigue en el formulario


def test_hu02_crear_limites_cliente_50_y_51(driver, base_url):
    login(driver, base_url)
    crear_factura(driver, base_url, "F-50", "C" * 50, "10")
    assert "creada correctamente" in mensajes(driver, "ok")
    crear_factura(driver, base_url, "F-51", "C" * 51, "10")
    assert "no puede exceder 50 caracteres" in mensajes(driver, "error")
