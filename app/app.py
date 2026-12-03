"""Control de Facturas - app base para las pruebas Selenium (Tarea 4).

Login + CRUD de facturas con validaciones. Usa SQLite (en memoria o archivo).
"""
import sqlite3
from functools import wraps

from flask import Flask, flash, g, redirect, render_template, request, session, url_for

USUARIO = "admin"
CLAVE = "Admin123*"
MONTO_MAX = 999_999_999.99
CLIENTE_MAX = 50
ESTADOS = ["Pendiente", "Pagada", "Anulada"]


def create_app(db_path="facturas.db"):
    app = Flask(__name__)
    app.config.update(SECRET_KEY="dev-selenium", DB_PATH=db_path)

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_):
        db = g.pop("db", None)
        if db:
            db.close()

    with app.app_context():
        get_db().execute(
            """CREATE TABLE IF NOT EXISTS facturas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero TEXT NOT NULL UNIQUE,
                cliente TEXT NOT NULL,
                monto REAL NOT NULL,
                estado TEXT NOT NULL
            )"""
        )
        get_db().commit()

    def login_required(view):
        @wraps(view)
        def wrapped(*a, **kw):
            if not session.get("user"):
                return redirect(url_for("login"))
            return view(*a, **kw)
        return wrapped

    def validar(form, id_actual=None):
        errores = []
        numero = form.get("numero", "").strip()
        cliente = form.get("cliente", "").strip()
        monto_txt = form.get("monto", "").strip()
        estado = form.get("estado", "")
        if not numero:
            errores.append("El número de factura es obligatorio.")
        else:
            fila = get_db().execute("SELECT id FROM facturas WHERE numero=?", (numero,)).fetchone()
            if fila and fila["id"] != id_actual:
                errores.append("Ya existe una factura con ese número.")
        if not cliente:
            errores.append("El cliente es obligatorio.")
        elif len(cliente) > CLIENTE_MAX:
            errores.append(f"El cliente no puede exceder {CLIENTE_MAX} caracteres.")
        monto = None
        try:
            monto = float(monto_txt)
            if monto <= 0:
                errores.append("El monto debe ser mayor que 0.")
            elif monto > MONTO_MAX:
                errores.append("El monto excede el máximo permitido.")
        except ValueError:
            errores.append("El monto debe ser un número válido.")
        if estado not in ESTADOS:
            errores.append("Estado inválido.")
        return errores, dict(numero=numero, cliente=cliente, monto=monto, estado=estado)

    @app.route("/")
    def index():
        return redirect(url_for("facturas") if session.get("user") else url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            if request.form.get("usuario") == USUARIO and request.form.get("clave") == CLAVE:
                session["user"] = USUARIO
                return redirect(url_for("facturas"))
            flash("Usuario o contraseña incorrectos.", "error")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/facturas")
    @login_required
    def facturas():
        q = request.args.get("q", "").strip()
        db = get_db()
        if q:
            filas = db.execute(
                "SELECT * FROM facturas WHERE numero LIKE ? OR cliente LIKE ? ORDER BY id",
                (f"%{q}%", f"%{q}%"),
            ).fetchall()
        else:
            filas = db.execute("SELECT * FROM facturas ORDER BY id").fetchall()
        return render_template("facturas.html", facturas=filas, q=q)

    @app.route("/facturas/nueva", methods=["GET", "POST"])
    @login_required
    def nueva():
        if request.method == "POST":
            errores, d = validar(request.form)
            if errores:
                for e in errores:
                    flash(e, "error")
                return render_template("form.html", titulo="Nueva factura", f=request.form, estados=ESTADOS)
            get_db().execute(
                "INSERT INTO facturas (numero, cliente, monto, estado) VALUES (?,?,?,?)",
                (d["numero"], d["cliente"], d["monto"], d["estado"]),
            )
            get_db().commit()
            flash("Factura creada correctamente.", "ok")
            return redirect(url_for("facturas"))
        return render_template("form.html", titulo="Nueva factura", f={}, estados=ESTADOS)

    @app.route("/facturas/<int:fid>/editar", methods=["GET", "POST"])
    @login_required
    def editar(fid):
        fila = get_db().execute("SELECT * FROM facturas WHERE id=?", (fid,)).fetchone()
        if not fila:
            return redirect(url_for("facturas"))
        if request.method == "POST":
            errores, d = validar(request.form, id_actual=fid)
            if errores:
                for e in errores:
                    flash(e, "error")
                return render_template("form.html", titulo="Editar factura", f=request.form, estados=ESTADOS)
            get_db().execute(
                "UPDATE facturas SET numero=?, cliente=?, monto=?, estado=? WHERE id=?",
                (d["numero"], d["cliente"], d["monto"], d["estado"], fid),
            )
            get_db().commit()
            flash("Factura actualizada correctamente.", "ok")
            return redirect(url_for("facturas"))
        return render_template("form.html", titulo="Editar factura", f=fila, estados=ESTADOS)

    @app.route("/facturas/<int:fid>/eliminar", methods=["POST"])
    @login_required
    def eliminar(fid):
        get_db().execute("DELETE FROM facturas WHERE id=?", (fid,))
        get_db().commit()
        flash("Factura eliminada correctamente.", "ok")
        return redirect(url_for("facturas"))

    return app


if __name__ == "__main__":
    create_app().run(port=5000, debug=True)
