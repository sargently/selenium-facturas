"""HU-04: Editar factura."""
from selenium.webdriver.common.by import By

from helpers import click_y_esperar, crear_factura, filas, login, mensajes


def _abrir_edicion(driver, base_url):
    login(driver, base_url)
    crear_factura(driver, base_url, "F-300", "Cliente Original", "1000")
    click_y_esperar(driver, driver.find_element(By.CSS_SELECTOR, ".btn-editar"))


def _reescribir(driver, campo, valor):
    el = driver.find_element(By.ID, campo)
    el.clear()
    el.send_keys(valor)


def test_hu04_editar_camino_feliz(driver, base_url):
    _abrir_edicion(driver, base_url)
    _reescribir(driver, "cliente", "Cliente Modificado")
    driver.find_element(By.ID, "estado").send_keys("Pagada")
    click_y_esperar(driver, driver.find_element(By.ID, "btn-guardar"))
    assert "actualizada correctamente" in mensajes(driver, "ok")
    fila = filas(driver)[0].text
    assert "Cliente Modificado" in fila and "Pagada" in fila


def test_hu04_editar_negativo_cliente_vacio(driver, base_url):
    _abrir_edicion(driver, base_url)
    _reescribir(driver, "cliente", "")
    click_y_esperar(driver, driver.find_element(By.ID, "btn-guardar"))
    assert "cliente es obligatorio" in mensajes(driver, "error")


def test_hu04_editar_limites_monto_maximo_y_excedido(driver, base_url):
    _abrir_edicion(driver, base_url)
    _reescribir(driver, "monto", "1000000000")
    click_y_esperar(driver, driver.find_element(By.ID, "btn-guardar"))
    assert "excede el máximo" in mensajes(driver, "error")
    _reescribir(driver, "monto", "999999999.99")
    click_y_esperar(driver, driver.find_element(By.ID, "btn-guardar"))
    assert "actualizada correctamente" in mensajes(driver, "ok")
