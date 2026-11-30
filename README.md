# Punto y Papel ✏️

## Descripción
Página web de una papelería escolar y de oficina. Permite consultar un catálogo, buscar artículos y administrar productos.

## Funciones
- Mostrar la página principal y el catálogo.
- Buscar productos por nombre.
- Iniciar y cerrar sesión.
- Agregar, editar y eliminar productos.
- Consultar la página de contacto.

## Tecnologías
Python, Flask, HTML, CSS, JavaScript, SQLite y MongoDB.

## Instalación
1. Instala Python y MongoDB.
2. Abre esta carpeta en Visual Studio Code.
3. Ejecuta `pip install -r requirements.txt`.
4. Inicia MongoDB.
5. Ejecuta `python app.py`.
6. Abre `http://127.0.0.1:5000`.

## Acceso de administrador
Usuario: `admin`

Contraseña: `papeleria123`

## Bases de datos
SQLite guarda los usuarios y MongoDB guarda los productos.

## Nota
Proyecto escolar. El formulario de contacto solo muestra un mensaje y no envía correos. Las rutas administrativas son una demostración y deben protegerse antes de publicar la página.


## Elementos visuales adicionales
- Favicon personalizado en `static/img/favicon.svg`.
- Mapa de referencia del centro de Romita, Guanajuato, en la página de contacto.
- Imagen clicable en Inicio que lleva al catálogo.
- Listas ordenadas y desordenadas en la página de inicio.
