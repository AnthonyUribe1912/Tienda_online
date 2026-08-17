import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Usuario, Producto, ProductoFisico, ProductoDigital, ProductoPerecible
from auth import login_requerido, rol_requerido

app = Flask(__name__)
app.config['SECRET_KEY'] = 'clave_secreta_super_segura'
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:postgres@localhost:5432/tienda_online'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# CONFIGURACIÓN PARA SUBIDA DE ARCHIVOS DE IMAGEN
UPLOAD_FOLDER = os.path.join(app.root_path, 'static/uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db.init_app(app)

# Función auxiliar para validar extensión
def extension_valida(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Función auxiliar para procesar y guardar la imagen
def guardar_imagen(request_file):
    if request_file and request_file.filename != '' and extension_valida(request_file.filename):
        filename = secure_filename(request_file.filename)
        # Asegura que la carpeta exista
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        request_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        return filename
    return 'default.jpg'


# ==========================================
# RUTAS DE INICIO Y AUTENTICACIÓN
# ==========================================

@app.route("/")
def inicio():
    productos = Producto.query.filter_by(activo=True).all()
    return render_template("index.html", productos=productos)


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        email = request.form.get("email")
        password = request.form.get("password")
        rol = request.form.get("rol", "cliente")

        if Usuario.query.filter_by(email=email).first():
            flash("El correo electrónico ya está registrado.", "danger")
            return redirect(url_for("registro"))

        password_hash = generate_password_hash(password)
        nuevo_usuario = Usuario(nombre=nombre, email=email, password_hash=password_hash, rol=rol)
        
        db.session.add(nuevo_usuario)
        db.session.commit()

        flash("Registro exitoso. ¡Ahora puedes iniciar sesión!", "success")
        return redirect(url_for("login"))

    return render_template("registro.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and check_password_hash(usuario.password_hash, password):
            session["usuario_id"] = usuario.id
            session["usuario_nombre"] = usuario.nombre
            session["usuario_rol"] = usuario.rol

            flash(f"¡Bienvenido, {usuario.nombre}!", "success")
            return redirect(url_for("inicio"))
        else:
            flash("Credenciales incorrectas. Intenta de nuevo.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Has cerrado sesión correctamente.", "info")
    return redirect(url_for("login"))


# ==========================================
# RUTAS DE GESTIÓN DE PRODUCTOS (SOLO ADMIN)
# ==========================================

@app.route("/productos/nuevo/fisico", methods=["GET", "POST"])
@rol_requerido("admin")
def nuevo_producto_fisico():
    if request.method == "POST":
        imagen_nombre = guardar_imagen(request.files.get("imagen"))

        producto = ProductoFisico(
            codigo=request.form["codigo"],
            nombre=request.form["nombre"],
            precio_base=float(request.form["precio_base"]),
            stock=int(request.form["stock"]),
            peso_kg=float(request.form["peso_kg"]),
            costo_envio_por_kg=float(request.form["costo_envio_por_kg"]),
            imagen=imagen_nombre
        )
        db.session.add(producto)
        db.session.commit()
        flash("Producto Físico creado exitosamente.", "success")
        return redirect(url_for("inicio"))
    return render_template("nuevo_fisico.html")


@app.route("/productos/nuevo/digital", methods=["GET", "POST"])
@rol_requerido("admin")
def nuevo_producto_digital():
    if request.method == "POST":
        imagen_nombre = guardar_imagen(request.files.get("imagen"))

        producto = ProductoDigital(
            codigo=request.form["codigo"],
            nombre=request.form["nombre"],
            precio_base=float(request.form["precio_base"]),
            stock=int(request.form["stock"]),
            tamano_mb=float(request.form.get("tamano_mb") or 0),
            url_descarga=request.form.get("url_descarga"),
            imagen=imagen_nombre
        )
        db.session.add(producto)
        db.session.commit()
        flash("Producto Digital creado exitosamente.", "success")
        return redirect(url_for("inicio"))
    return render_template("nuevo_digital.html")


@app.route("/productos/nuevo/perecible", methods=["GET", "POST"])
@rol_requerido("admin")
def nuevo_producto_perecible():
    if request.method == "POST":
        imagen_nombre = guardar_imagen(request.files.get("imagen"))

        producto = ProductoPerecible(
            codigo=request.form["codigo"],
            nombre=request.form["nombre"],
            precio_base=float(request.form["precio_base"]),
            stock=int(request.form["stock"]),
            dias_para_caducar=int(request.form["dias_para_caducar"]),
            imagen=imagen_nombre
        )
        db.session.add(producto)
        db.session.commit()
        flash("Producto Perecible creado exitosamente.", "success")
        return redirect(url_for("inicio"))
    return render_template("nuevo_perecible.html")


@app.route("/productos/<int:producto_id>/editar", methods=["GET", "POST"])
@rol_requerido("admin")
def editar_producto(producto_id):
    producto = Producto.query.get_or_404(producto_id)
    if request.method == "POST":
        producto.nombre = request.form["nombre"]
        producto.precio_base = float(request.form["precio_base"])
        producto.stock = int(request.form["stock"])

        # Si sube una nueva imagen, se reemplaza la anterior
        file = request.files.get("imagen")
        if file and file.filename != '':
            producto.imagen = guardar_imagen(file)

        if producto.tipo == "fisico":
            producto.peso_kg = float(request.form["peso_kg"])
            producto.costo_envio_por_kg = float(request.form["costo_envio_por_kg"])
        elif producto.tipo == "digital":
            producto.tamano_mb = float(request.form.get("tamano_mb") or 0)
            producto.url_descarga = request.form.get("url_descarga")
        elif producto.tipo == "perecible":
            producto.dias_para_caducar = int(request.form["dias_para_caducar"])

        db.session.commit()
        flash("Producto actualizado correctamente.", "success")
        return redirect(url_for("inicio"))

    return render_template("editar.html", producto=producto)


@app.route("/productos/<int:producto_id>/eliminar", methods=["POST"])
@rol_requerido("admin")
def eliminar_producto(producto_id):
    producto = Producto.query.get_or_404(producto_id)
    producto.activo = False
    db.session.commit()
    flash("Producto desactivado correctamente.", "warning")
    return redirect(url_for("inicio"))


# ==========================================
# RUTAS DEL CARRITO DE COMPRAS
# ==========================================

@app.route("/carrito/agregar/<int:producto_id>", methods=["POST"])
@login_requerido
def agregar_carrito(producto_id):
    producto = Producto.query.get_or_404(producto_id)
    carrito = session.get("carrito", {})
    clave = str(producto_id)
    
    carrito[clave] = carrito.get(clave, 0) + 1
    session["carrito"] = carrito
    
    flash(f"'{producto.nombre}' agregado al carrito.", "success")
    return redirect(request.referrer or url_for("inicio"))


@app.route("/carrito")
@login_requerido
def ver_carrito():
    carrito = session.get("carrito", {})
    items = []
    total = 0.0

    for clave, cantidad in carrito.items():
        producto = Producto.query.get(int(clave))
        if producto and producto.activo:
            subtotal = producto.precio_final() * cantidad
            total += subtotal
            items.append({"producto": producto, "cantidad": cantidad, "subtotal": subtotal})

    return render_template("carrito.html", items=items, total=total)


@app.route("/carrito/eliminar/<int:producto_id>", methods=["POST"])
@login_requerido
def eliminar_carrito(producto_id):
    carrito = session.get("carrito", {})
    clave = str(producto_id)

    if clave in carrito:
        del carrito[clave]
        session["carrito"] = carrito
        flash("Producto quitado del carrito.", "success")

    return redirect(url_for("ver_carrito"))


if __name__ == "__main__":
    app.run(debug=True)