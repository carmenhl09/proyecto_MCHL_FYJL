from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import check_password_hash
from pymongo import MongoClient
from bson.objectid import ObjectId
from bson.errors import InvalidId
import re

# CONFIGURACION DE FLASK
app = Flask(__name__)
app.secret_key = "punto_y_papel_clave_2026"

# CONEXION SQLITE: USUARIOS
def obtener_conexion():
    conexion = sqlite3.connect("papeleria.db")
    conexion.row_factory = sqlite3.Row
    return conexion

# CREAR TABLA DE USUARIOS
def crear_tabla_usuarios():
    conexion = obtener_conexion()
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            correo TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    usuario = conexion.execute(
        "SELECT * FROM usuarios WHERE correo = ?", ("admin",)
    ).fetchone()
    if usuario is None:
        conexion.execute(
            "INSERT INTO usuarios (correo, password) VALUES (?, ?)",
            ("admin", "scrypt:1024:8:1$puntoypapel2026$aa5961ddd6de322a5a2efeec799e4c351aea675205c213e05d96bafc8f01a56ab331709e5a7d4ff70b9934dae44c9c0682c48196bb3d2d7fa91815a8935de44b")
        )
    conexion.commit()
    conexion.close()

# CONEXION MONGODB: PRODUCTOS
cliente = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)
db = cliente["punto_y_papel"]
productos = db["productos"]

# FUNCION PARA CONVERTIR DOCUMENTOS MONGODB
def preparar_productos(documentos):
    resultado = []
    for documento in documentos:
        documento["id"] = str(documento["_id"])
        resultado.append(documento)
    return resultado

# PAGINA PRINCIPAL
@app.route("/")
def index():
    lista = preparar_productos(list(productos.find()))
    return render_template("index.html", productos=lista)

# PAGINA DEL CATALOGO
@app.route("/catalogo")
def catalogo():
    lista = preparar_productos(list(productos.find()))
    return render_template("catalogo.html", productos=lista)

# AGREGAR PRODUCTOS
@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        nombre = request.form["nombre"]
        categoria = request.form["categoria"]
        descripcion = request.form["descripcion"]
        precio = float(request.form["precio"])
        imagen = request.form["imagen"]
        productos.insert_one({
            "nombre": nombre,
            "categoria": categoria,
            "descripcion": descripcion,
            "precio": precio,
            "imagen": imagen
        })
        return redirect(url_for("admin"))
    return render_template("agregar.html")

# EDITAR PRODUCTOS
@app.route("/editar/<id>", methods=["GET", "POST"])
def editar(id):
    try:
        identificador = ObjectId(id)
    except InvalidId:
        return "Identificador no valido", 400
    if request.method == "POST":
        nombre = request.form["nombre"]
        categoria = request.form["categoria"]
        descripcion = request.form["descripcion"]
        precio = float(request.form["precio"])
        imagen = request.form["imagen"]
        productos.update_one(
            {"_id": identificador},
            {"$set": {
                "nombre": nombre,
                "categoria": categoria,
                "descripcion": descripcion,
                "precio": precio,
                "imagen": imagen
            }}
        )
        return redirect(url_for("admin"))
    producto = productos.find_one({"_id": identificador})
    if producto is None:
        return "No se encontro el producto", 404
    producto["id"] = str(producto["_id"])
    return render_template("editar.html", producto=producto)

# ELIMINAR PRODUCTOS
@app.route("/eliminar/<id>")
def eliminar(id):
    try:
        identificador = ObjectId(id)
    except InvalidId:
        return "Identificador no valido", 400
    productos.delete_one({"_id": identificador})
    return redirect(url_for("admin"))

# BUSCAR PRODUCTOS
@app.route("/buscar")
def buscar():
    nombre = request.args.get("nombre", "")
    lista = preparar_productos(list(productos.find({
        "nombre": {
            "$regex": re.escape(nombre),
            "$options": "i"
        }
    })))
    mensaje = None
    if not lista:
        mensaje = "No se encontro ningun producto"
    return render_template("catalogo.html", productos=lista, mensaje=mensaje)

# INICIAR SESION CON SQLITE
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form["correo"]
        password = request.form["password"]
        conexion = obtener_conexion()
        usuario = conexion.execute(
            "SELECT * FROM usuarios WHERE correo = ?", (correo,)
        ).fetchone()
        conexion.close()
        if usuario and check_password_hash(usuario["password"], password):
            session["usuario"] = usuario["correo"]
            return redirect(url_for("admin"))
        return render_template("login.html", mensaje="Usuario o contraseña incorrectos")
    return render_template("login.html")

# PAGINA DE ADMINISTRACION
@app.route("/admin")
def admin():
    lista = preparar_productos(list(productos.find()))
    return render_template("admin.html", productos=lista)

# CERRAR SESION
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# PAGINA DE CONTACTO
@app.route("/contacto", methods=["GET", "POST"])
def contacto():
    if request.method == "POST":
        return render_template("contacto.html", mensaje="¡Gracias por comunicarte con nosotros!")
    return render_template("contacto.html")

# EJECUTAR APLICACION
if __name__ == "__main__":
    crear_tabla_usuarios()
    app.run(debug=True)
