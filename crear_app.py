codigo = r'''import os, sqlite3
from functools import wraps
from flask import Flask, render_template_string, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "clave-secreta-tarea4-selenium"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "productos.db")
USUARIO_VALIDO = "admin"
CONTRASENA_VALIDA = "Admin123!"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, precio REAL NOT NULL, stock INTEGER NOT NULL)")
        if conn.execute("SELECT COUNT(*) AS t FROM productos").fetchone()["t"] == 0:
            conn.execute("INSERT INTO productos (nombre, precio, stock) VALUES (?,?,?)", ("Martillo de acero", 450.0, 25))
            conn.execute("INSERT INTO productos (nombre, precio, stock) VALUES (?,?,?)", ("Destornillador plano", 180.5, 40))

def login_required(f):
    @wraps(f)
    def dec(*a, **kw):
        return redirect(url_for("login")) if not session.get("usuario") else f(*a, **kw)
    return dec

def validar_producto(n_raw, p_raw, s_raw):
    err, n = [], (n_raw or "").strip()
    if not n: err.append("El nombre es obligatorio.")
    elif len(n) < 3 or len(n) > 50: err.append("El nombre debe tener entre 3 y 50 caracteres.")
    try:
        p = float(p_raw)
        if p <= 0 or p > 999999: err.append("El precio debe ser mayor a 0 y hasta 999999.")
    except: err.append("El precio debe ser un numero valido."); p = None
    try:
        ss = str(s_raw).strip()
        if "." in ss: raise ValueError()
        s = int(ss)
        if s < 0 or s > 10000: err.append("El stock debe estar entre 0 y 10000.")
    except: err.append("El stock debe ser un entero valido."); s = None
    return err, n, p, s

STY = "<style>body{font-family:Arial,sans-serif;max-width:860px;margin:30px auto;padding:0 16px;background:#f6f8fa;color:#222}.card{background:#fff;padding:20px;border-radius:8px;box-shadow:0 2px 6px rgba(0,0,0,0.08);margin-bottom:18px}input,button{padding:8px 10px;margin:4px 0;border-radius:5px;border:1px solid #ccc}button{background:#0d6efd;color:#fff;border:none;cursor:pointer}button.danger{background:#dc3545}button.secondary{background:#6c757d}table{width:100%;border-collapse:collapse;margin-top:12px}th,td{border:1px solid #ddd;padding:8px;text-align:left}th{background:#eef2f7}.error{background:#fdecea;color:#842029;border:1px solid #f5c2c7;padding:10px;border-radius:5px;margin-bottom:12px}.ok{background:#d1e7dd;color:#0f5132;border:1px solid #badbcc;padding:10px;border-radius:5px;margin-bottom:12px}.topbar{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}.grid{display:grid;grid-template-columns:2fr 1fr 1fr auto;gap:8px;align-items:end}</style>"

LOGIN = STY + """
<div class="card" style="max-width:420px;margin:60px auto">
  <h2>Iniciar Sesion</h2>
  {% for c,m in get_flashed_messages(true) %}<div class="{{ 'error' if c=='error' else 'ok' }}" id="mensaje-flash">{{ m }}</div>{% endfor %}
  <form method="POST" action="{{ url_for('login') }}" id="form-login" novalidate>
    <label for="usuario">Usuario</label><br>
    <input type="text" id="usuario" name="usuario" maxlength="30" style="width:100%;box-sizing:border-box">
    <label for="contrasena">Contrasena</label><br>
    <input type="password" id="contrasena" name="contrasena" maxlength="40" style="width:100%;box-sizing:border-box">
    <div style="margin-top:12px"><button type="submit" id="btn-login" style="width:100%">Entrar</button></div>
  </form>
</div>
"""

PROD = STY + """
<div class="topbar">
  <div><strong>Usuario:</strong> <span id="usuario-actual">{{ usuario }}</span></div>
  <form method="POST" action="{{ url_for('logout') }}" style="margin:0"><button type="submit" id="btn-logout" class="secondary">Cerrar sesion</button></form>
</div>
{% for c,m in get_flashed_messages(true) %}<div class="{{ 'error' if c=='error' else 'ok' }}" id="mensaje-flash">{{ m }}</div>{% endfor %}
<div class="card">
  <h2>{{ 'Editar Producto' if prod_edit else 'Nuevo Producto' }}</h2>
  <form method="POST" action="{{ url_for('actualizar', prod_id=prod_edit['id']) if prod_edit else url_for('crear') }}" id="form-producto" novalidate>
    <div class="grid">
      <div><label for="nombre">Nombre (3-50)</label><input type="text" id="nombre" name="nombre" style="width:100%;box-sizing:border-box" value="{{ prod_edit['nombre'] if prod_edit else fdata.get('nombre','') }}"></div>
      <div><label for="precio">Precio (1-999999)</label><input type="text" id="precio" name="precio" style="width:100%;box-sizing:border-box" value="{{ prod_edit['precio'] if prod_edit else fdata.get('precio','') }}"></div>
      <div><label for="stock">Stock (0-10000)</label><input type="text" id="stock" name="stock" style="width:100%;box-sizing:border-box" value="{{ prod_edit['stock'] if prod_edit else fdata.get('stock','') }}"></div>
      <div>
        <button type="submit" id="btn-guardar">{{ 'Actualizar' if prod_edit else 'Crear' }}</button>
        {% if prod_edit %}<a href="{{ url_for('productos') }}"><button type="button" class="secondary">Cancelar</button></a>{% endif %}
      </div>
    </div>
  </form>
</div>
<div class="card">
  <h2>Listado de Productos</h2>
  <form method="GET" action="{{ url_for('productos') }}" id="form-buscar" style="display:flex;gap:8px">
    <input type="text" id="buscar" name="buscar" placeholder="Buscar por nombre..." value="{{ buscar }}" style="flex:1">
    <button type="submit" id="btn-buscar">Buscar</button>
    {% if buscar %}<a href="{{ url_for('productos') }}"><button type="button" class="secondary" id="btn-limpiar">Limpiar</button></a>{% endif %}
  </form>
  <table id="tabla-productos">
    <thead><tr><th>ID</th><th>Nombre</th><th>Precio</th><th>Stock</th><th>Acciones</th></tr></thead>
    <tbody>
      {% for p in productos %}
      <tr data-nombre="{{ p['nombre'] }}">
        <td>{{ p['id'] }}</td>
        <td class="col-nombre">{{ p['nombre'] }}</td>
        <td class="col-precio">{{ p['precio'] }}</td>
        <td class="col-stock">{{ p['stock'] }}</td>
        <td style="white-space:nowrap">
          <a href="{{ url_for('editar', prod_id=p['id']) }}"><button type="button" class="btn-editar">Editar</button></a>
          <form method="POST" action="{{ url_for('eliminar', prod_id=p['id']) }}" style="display:inline"><button type="submit" class="danger btn-eliminar">Eliminar</button></form>
        </td>
      </tr>
      {% else %}
      <tr><td colspan="5" id="sin-resultados">No hay productos registrados.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
"""

@app.route("/")
def index(): return redirect(url_for("productos") if session.get("usuario") else url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u, c = (request.form.get("usuario") or "").strip(), request.form.get("contrasena") or ""
        if not u or not c: flash("Debe ingresar usuario y contrasena.", "error"); return render_template_string(LOGIN), 400
        if len(u) > 30 or len(c) > 40: flash("Usuario o contrasena exceden el limite permitido.", "error"); return render_template_string(LOGIN), 400
        if u == USUARIO_VALIDO and c == CONTRASENA_VALIDA: session["usuario"] = u; flash("Sesion iniciada correctamente.", "ok"); return redirect(url_for("productos"))
        flash("Credenciales invalidas.", "error"); return render_template_string(LOGIN), 401
    return render_template_string(LOGIN)

@app.route("/logout", methods=["POST"])
def logout(): session.clear(); flash("Sesion cerrada.", "ok"); return redirect(url_for("login"))

def filas_prod(b=""):
    with get_db() as conn:
        return conn.execute("SELECT * FROM productos WHERE LOWER(nombre) LIKE LOWER(?) ORDER BY id DESC", (f"%{b}%",)).fetchall() if b else conn.execute("SELECT * FROM productos ORDER BY id DESC").fetchall()

@app.route("/productos")
@login_required
def productos():
    b = (request.args.get("buscar") or "").strip()
    return render_template_string(PROD, usuario=session["usuario"], productos=filas_prod(b), prod_edit=None, fdata={}, buscar=b)

@app.route("/productos/crear", methods=["POST"])
@login_required
def crear():
    err, n, p, s = validar_producto(request.form.get("nombre"), request.form.get("precio"), request.form.get("stock"))
    if err:
        for e in err: flash(e, "error")
        return render_template_string(PROD, usuario=session["usuario"], productos=filas_prod(), prod_edit=None, fdata=request.form, buscar=""), 400
    with get_db() as conn: conn.execute("INSERT INTO productos (nombre, precio, stock) VALUES (?,?,?)", (n, p, s))
    flash("Producto creado correctamente.", "ok"); return redirect(url_for("productos"))

@app.route("/productos/editar/<int:prod_id>")
@login_required
def editar(prod_id):
    with get_db() as conn: row = conn.execute("SELECT * FROM productos WHERE id=?", (prod_id,)).fetchone()
    if not row: flash("Producto no encontrado.", "error"); return redirect(url_for("productos"))
    return render_template_string(PROD, usuario=session["usuario"], productos=filas_prod(), prod_edit=row, fdata={}, buscar="")

@app.route("/productos/actualizar/<int:prod_id>", methods=["POST"])
@login_required
def actualizar(prod_id):
    err, n, p, s = validar_producto(request.form.get("nombre"), request.form.get("precio"), request.form.get("stock"))
    with get_db() as conn:
        row = conn.execute("SELECT * FROM productos WHERE id=?", (prod_id,)).fetchone()
        if not row: flash("Producto no encontrado.", "error"); return redirect(url_for("productos"))
        if err:
            for e in err: flash(e, "error")
            return render_template_string(PROD, usuario=session["usuario"], productos=filas_prod(), prod_edit=row, fdata=request.form, buscar=""), 400
        conn.execute("UPDATE productos SET nombre=?, precio=?, stock=? WHERE id=?", (n, p, s, prod_id))
    flash("Producto actualizado correctamente.", "ok"); return redirect(url_for("productos"))

@app.route("/productos/eliminar/<int:prod_id>", methods=["POST"])
@login_required
def eliminar(prod_id):
    with get_db() as conn: cur = conn.execute("DELETE FROM productos WHERE id=?", (prod_id,))
    flash("Producto eliminado correctamente." if cur.rowcount else "Producto no encontrado para eliminar.", "ok" if cur.rowcount else "error")
    return redirect(url_for("productos"))

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
'''

open("app.py", "w", encoding="utf-8").write(codigo.lstrip("\n"))
print("app.py generado correctamente")