# Control de Facturas — Pruebas Automatizadas con Selenium (Python)

Tarea 4 · Actividad individual · Gabriela Ramírez (matrícula 20250993) · ITLA

App propia (Flask + SQLite) con **login** y **CRUD de facturas**, automatizada con **Selenium WebDriver (Python + pytest)**. No se usa Selenium IDE.

## Estructura
```
app/                 App Flask (login + CRUD + validaciones)
tests/               Pruebas Selenium (una por historia x camino feliz / negativa / límites)
reports/reporte.html Reporte HTML (autocontenido, con capturas incrustadas)
reports/screenshots/ Capturas automáticas de cada escenario (PASS_/FAIL_)
docs/                Historias de usuario (CSV para importar a Jira + versión .md)
```

## Cómo ejecutar
```bash
python -m venv venv && venv\Scripts\activate      # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
pytest                      # headless; genera reports/reporte.html y las capturas
set HEADED=1 && pytest      # (Windows) con navegador visible, ideal para grabar el video
```
Requiere Google Chrome. Selenium Manager descarga el chromedriver correcto automáticamente.
La app no hace falta levantarla: cada prueba arranca su propio servidor con base de datos limpia.
Credenciales de la app: `admin` / `Admin123*`.

## Cobertura (24 casos)
| Historia | Camino feliz | Negativa | Límites |
|---|---|---|---|
| HU-01 Login | ✅ | ✅ | vacíos, 500 caracteres |
| HU-02 Crear | ✅ | vacíos, duplicado | monto 0.01 / 999,999,999.99 / 0 / negativo / excedido / texto; cliente 50 vs 51 |
| HU-03 Buscar | ✅ | sin resultados | vacío, caracteres especiales/SQL |
| HU-04 Editar | ✅ | cliente vacío | monto máximo y excedido |
| HU-05 Eliminar | ✅ | acceso sin sesión | último registro + cierre de sesión |

## Historias de usuario
Importar `docs/historias_usuario_jira.csv` en Jira (Configuración > Sistema > Importación externa > CSV). Cada historia incluye criterios de aceptación y rechazo.
