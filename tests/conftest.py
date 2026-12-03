"""Fixtures: servidor Flask por prueba, navegador Chrome y capturas automáticas."""
import base64
import os
import sys
import tempfile
import threading
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
from app import create_app  # noqa: E402

SHOTS = ROOT / "reports" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)


def pytest_sessionstart(session):
    """Cada ejecución arranca con capturas nuevas (sin restos de corridas anteriores)."""
    for vieja in SHOTS.glob("*.png"):
        vieja.unlink()


@pytest.fixture
def base_url():
    """Levanta la app con una BD limpia para cada prueba (aislamiento total)."""
    fd, db = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    server = make_server("127.0.0.1", 0, create_app(db), threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    os.remove(db)


@pytest.fixture
def driver(request):
    opts = Options()
    if os.getenv("HEADED") != "1":  # HEADED=1 para ver el navegador (grabación del video)
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1280,900")
    opts.add_argument("--no-sandbox")
    for flag in ("--disable-background-networking", "--disable-component-update", "--no-first-run",
                 "--disable-sync", "--disable-default-apps", "--disable-extensions"):
        opts.add_argument(flag)
    opts.page_load_strategy = "normal"
    opts.add_argument("--disable-dev-shm-usage")
    # Por defecto Selenium Manager descarga el driver correcto solo.
    # CHROMEDRIVER_PATH es opcional (por si estás sin internet o con un driver propio).
    ruta = os.getenv("CHROMEDRIVER_PATH")
    drv = webdriver.Chrome(service=Service(ruta) if ruta else Service(), options=opts)
    drv.implicitly_wait(3)
    drv.set_page_load_timeout(20)
    request.node.driver = drv
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Captura de pantalla automática de CADA escenario, pase o falle."""
    outcome = yield
    rep = outcome.get_result()
    if rep.when != "call":
        return
    drv = getattr(item, "driver", None)
    if not drv:
        return
    estado = "PASS" if rep.passed else "FAIL"
    archivo = SHOTS / f"{estado}_{item.name}.png"
    try:
        drv.save_screenshot(str(archivo))
        b64 = base64.b64encode(archivo.read_bytes()).decode()
        from pytest_html import extras
        rep.extras = getattr(rep, "extras", []) + [extras.png(b64, name=archivo.name)]
    except Exception as exc:  # no romper la suite por la captura
        print("No se pudo capturar pantalla:", exc)


def pytest_html_report_title(report):
    report.title = "Reporte de Pruebas Automatizadas - Control de Facturas (Selenium)"
