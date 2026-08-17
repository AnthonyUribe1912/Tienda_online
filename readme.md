# 🛒 Tienda Online — Flask & SQLAlchemy

Una aplicación web de comercio electrónico desarrollada con **Flask**, **PostgreSQL** y **SQLAlchemy**, implementando arquitectura orientada a objetos (POO) con **polimorfismo**, control de acceso basado en roles (**RBAC**), gestión de sesiones para el carrito de compras y subida de archivos multimedia.

---

## 🚀 Características Principales

### 1. Modelos de Productos con Polimorfismo
El sistema soporta distintos tipos de productos heredados de una clase base `Producto`, cada uno con su propio cálculo de `precio_final()` e información técnica (`ficha()`):
* 📦 **Producto Físico:** Incluye cálculo dinámico de costo de envío según el peso ($PrecioBase + Peso \times CostoEnvio$).
* 💾 **Producto Digital:** Incluye tamaño en MB y enlace de descarga.
* 🍎 **Producto Perecible:** Aplica un **50% de descuento automático** si le quedan 3 días o menos para caducar.

### 2. Control de Acceso y Seguridad (RBAC)
La seguridad está gestionada por decoradores personalizados en `auth.py`:
* `@login_requerido`: Exige una sesión activa.
* `@rol_requerido('admin')`: Restringe el acceso a rutas administrativas únicamente a usuarios con rol de **Administrador**.

### 3. Carrito de Compras en Sesión
* Los clientes pueden agregar productos, modificar cantidades y eliminar ítems.
* Los subtotales y el total acumulado se calculan dinámicamente utilizando el polimorfismo de `precio_final()`.

### 4. Gestión de Imágenes
* Los administradores pueden subir imágenes (`.png`, `.jpg`, `.jpeg`, `.webp`) al crear o editar productos.
* Las imágenes se almacenan en `static/uploads/` y se renderizan dinámicamente en las tarjetas del catálogo.

---

## 👥 Usuarios para Pruebas

Para probar las distintas vistas e interfaces de la aplicación, puedes utilizar los siguientes usuarios cargados en el sistema:

| Rol | Correo Electrónico | Contraseña | Permisos / Funcionalidades |
| :--- | :--- | :--- | :--- |
| **Administrador** | `admin@tienda.com` | `admin123` | Acceso a **⚙️ Panel Admin**, crear productos (Físicos, Digitales, Perecibles), editar y desactivar productos. |
| **Cliente** | `cliente@tienda.com` | `cliente123` | Acceso a **🛍️ Mi Carrito**, agregar productos desde el catálogo y realizar compras. |

---

## 🛠️ Tecnologías Utilizadas

* **Backend:** Python 3, Flask
* **Base de Datos:** PostgreSQL, SQLAlchemy (ORM)
* **Seguridad:** Werkzeug (Hashing de contraseñas con PBKDF2), Decoradores personalizados
* **Frontend:** HTML5, CSS3, Bootstrap 5, Jinja2

---

## 💻 Instalación y Configuración Local

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/AnthonyUribe1912/Tienda_online.git](https://github.com/AnthonyUribe1912/Tienda_online.git)
   cd Tienda_online

Crear y activar el entorno virtual:

Bash
python -m venv venv
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate
Instalar dependencias:

Bash
pip install flask flask-sqlalchemy psycopg2-binary werkzeug
Configurar la base de datos:
Asegúrate de tener PostgreSQL corriendo y actualiza la URI en app.py:

Python
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://usuario:password@localhost:5432/tienda_online'
Crear las tablas en PostgreSQL:

Bash
python -c "from app import app; from models import db; app.app_context().push(); db.create_all()"
Ejecutar la aplicación:

Bash
python app.py