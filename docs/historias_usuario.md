# Historias de usuario - Control de Facturas

## HU-01 - Como usuario administrador quiero iniciar sesión para acceder al sistema de facturas
**Aceptación**
- Con usuario admin y clave correcta, el sistema me redirige a /facturas y muestra el listado.
- Se muestra el encabezado 'Facturas' y el botón Salir.

**Rechazo**
- Con clave o usuario incorrectos, permanece en /login y muestra 'Usuario o contraseña incorrectos.'
- Con campos vacíos o de 500 caracteres no se concede acceso.
- Sin sesión, /facturas redirige a /login.

**Pruebas:** `test_hu01_login.py (3 pruebas + 3 casos de límite)`

## HU-02 - Como usuario quiero crear una factura para registrar los cobros a clientes
**Aceptación**
- Con número, cliente (≤50), monto (0.01–999,999,999.99) y estado válidos, se crea y aparece en la lista con mensaje 'Factura creada correctamente.'
- Los límites 0.01, 999999999.99 y cliente de 50 caracteres son aceptados.

**Rechazo**
- Campos vacíos muestran errores de obligatoriedad y no se guarda.
- Número duplicado muestra 'Ya existe una factura con ese número.'
- Monto 0, negativo, > máximo o no numérico es rechazado.
- Cliente de 51 caracteres es rechazado.

**Pruebas:** `test_hu02_crear.py`

## HU-03 - Como usuario quiero listar y buscar facturas para encontrarlas rápido
**Aceptación**
- Buscar por número o cliente muestra solo coincidencias.
- Búsqueda vacía lista todas las facturas.

**Rechazo**
- Búsqueda sin coincidencias muestra 'No hay facturas para mostrar.'
- Texto con caracteres especiales / SQL ('; DROP TABLE...) no rompe el sistema ni borra datos.

**Pruebas:** `test_hu03_listar_buscar.py`

## HU-04 - Como usuario quiero editar una factura para corregir sus datos
**Aceptación**
- Al modificar cliente y estado y guardar, la lista refleja los cambios con 'Factura actualizada correctamente.'
- Monto 999999999.99 (límite máximo) es aceptado al editar.

**Rechazo**
- Cliente vacío es rechazado con 'El cliente es obligatorio.'
- Monto 1000000000 es rechazado con 'El monto excede el máximo permitido.'

**Pruebas:** `test_hu04_editar.py`

## HU-05 - Como usuario quiero eliminar facturas y cerrar sesión de forma segura
**Aceptación**
- Al eliminar una factura desaparece de la lista con 'Factura eliminada correctamente.'
- Eliminar el último registro deja la tabla vacía con 'No hay facturas para mostrar.'
- Salir cierra la sesión y vuelve a /login.

**Rechazo**
- Sin iniciar sesión no se puede acceder a /facturas ni /facturas/nueva (redirige a /login).
- Eliminar una factura no afecta a las demás.

**Pruebas:** `test_hu05_eliminar.py`
