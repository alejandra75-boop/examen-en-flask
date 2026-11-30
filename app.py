
import os
import re
import unicodedata
from flask import Flask, render_template, request, redirect, url_for, session
import psycopg

app = Flask(__name__)

# Configuración de seguridad
app.secret_key = os.environ.get("SECRET_KEY", "clave-temporal-examen")

# Conexión con Neon
DATABASE_URL = os.environ.get("DATABASE_URL")

# =====================================
# PREGUNTAS DEL EXAMEN
# =====================================

preguntas = [
    {
        "id": 1,
        "tipo": "opcion",
        "pregunta": "¿Qué significa HTML?",
        "opciones": [
            "a) HyperText Markup Language",
            "b) HighText Machine Language",
            "c) HyperTool Modern Language",
            "d) Home Text Main Language"
        ],
        "respuesta": "a"
    },
    {
        "id": 2,
        "tipo": "opcion",
        "pregunta": "¿Para qué sirve Flask?",
        "opciones": [
            "a) Para editar imágenes",
            "b) Para desarrollar aplicaciones web con Python",
            "c) Para crear presentaciones",
            "d) Para diseñar videojuegos"
        ],
        "respuesta": "b"
    },
    {
        "id": 3,
        "tipo": "opcion",
        "pregunta": "¿Qué es Jinja 2?",
        "opciones": [
            "a) Un lenguaje de programación",
            "b) Un motor de plantillas para Python",
            "c) Una base de datos",
            "d) Un sistema operativo"
        ],
        "respuesta": "b"
    },
    {
        "id": 4,
        "tipo": "opcion",
        "pregunta": "¿Qué es GitHub?",
        "opciones": [
            "a) Un navegador web",
            "b) Una plataforma para alojar y compartir código",
            "c) Un lenguaje de programación",
            "d) Un editor de imágenes"
        ],
        "respuesta": "b"
    },
    {
        "id": 5,
        "tipo": "opcion",
        "pregunta": "¿Qué es SQLite?",
        "opciones": [
            "a) Un editor de texto",
            "b) Un framework",
            "c) Un sistema de gestión de bases de datos",
            "d) Un lenguaje de diseño"
        ],
        "respuesta": "c"
    },
    {
        "id": 6,
        "tipo": "opcion",
        "pregunta": "¿Qué es una base de datos?",
        "opciones": [
            "a) Un conjunto organizado de información",
            "b) Una página web",
            "c) Un programa para dibujar",
            "d) Un sistema operativo"
        ],
        "respuesta": "a"
    },
    {
        "id": 7,
        "tipo": "opcion",
        "pregunta": "¿Qué significa MER?",
        "opciones": [
            "a) Modelo de Ejecución Rápida",
            "b) Modelo Entidad-Relación",
            "c) Método de Enlace Remoto",
            "d) Módulo de Edición Real"
        ],
        "respuesta": "b"
    },
    {
        "id": 8,
        "tipo": "opcion",
        "pregunta": "¿Para qué sirve ERD Editor?",
        "opciones": [
            "a) Para editar fotografías",
            "b) Para crear documentos",
            "c) Para diseñar diagramas entidad-relación",
            "d) Para reproducir videos"
        ],
        "respuesta": "c"
    },
    {
        "id": 9,
        "tipo": "opcion",
        "pregunta": "¿Cuál es la función principal de HTML?",
        "opciones": [
            "a) Estructurar páginas web",
            "b) Almacenar información",
            "c) Crear bases de datos",
            "d) Administrar archivos"
        ],
        "respuesta": "a"
    },
    {
        "id": 10,
        "tipo": "opcion",
        "pregunta": "¿Qué lenguaje se utiliza comúnmente con Flask?",
        "opciones": [
            "a) Java",
            "b) Python",
            "c) C++",
            "d) PHP"
        ],
        "respuesta": "b"
    },
    {
        "id": 11,
        "tipo": "verdadero_falso",
        "pregunta": "HTML permite estructurar el contenido de una página web.",
        "respuesta": "v"
    },
    {
        "id": 12,
        "tipo": "verdadero_falso",
        "pregunta": "Flask es un framework de Python.",
        "respuesta": "v"
    },
    {
        "id": 13,
        "tipo": "verdadero_falso",
        "pregunta": "GitHub sirve únicamente para editar fotografías.",
        "respuesta": "f"
    },
    {
        "id": 14,
        "tipo": "verdadero_falso",
        "pregunta": "SQLite permite almacenar y administrar información.",
        "respuesta": "v"
    },
    {
        "id": 15,
        "tipo": "verdadero_falso",
        "pregunta": "Jinja 2 permite utilizar plantillas dinámicas en aplicaciones web.",
        "respuesta": "v"
    },
    {
        "id": 16,
        "tipo": "completar",
        "pregunta": "__________ es una plataforma que permite guardar y compartir proyectos de programación.",
        "respuesta": "github"
    },
    {
        "id": 17,
        "tipo": "completar",
        "pregunta": "__________ es un sistema de gestión de bases de datos ligero.",
        "respuesta": "sqlite"
    },
    {
        "id": 18,
        "tipo": "completar",
        "pregunta": "El modelo __________ representa las entidades y relaciones de una base de datos.",
        "respuesta": "mer"
    },
    {
        "id": 19,
        "tipo": "completar",
        "pregunta": "Una __________ permite almacenar información de manera organizada.",
        "respuesta": "base de datos"
    },
    {
        "id": 20,
        "tipo": "completar",
        "pregunta": "__________ se utiliza para diseñar diagramas entidad-relación.",
        "respuesta": "erd editor"
    }
]

# =====================================
# CONEXIÓN Y TABLA DE NEON
# =====================================

def conectar_db():
    if not DATABASE_URL:
        raise RuntimeError("Falta configurar DATABASE_URL en Render.")

    return psycopg.connect(DATABASE_URL, connect_timeout=10)


def crear_tabla():
    with conectar_db() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS resultados (
                    id SERIAL PRIMARY KEY,
                    nombre VARCHAR(150) NOT NULL,
                    aciertos INTEGER NOT NULL,
                    errores INTEGER NOT NULL,
                    porcentaje NUMERIC(5,2) NOT NULL,
                    calificacion NUMERIC(3,1) NOT NULL,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)


# =====================================
# FUNCIONES AUXILIARES
# =====================================

def normalizar(texto):
    texto = texto.strip().lower()

    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    texto = re.sub(r"\s+", " ", texto)

    return texto


# =====================================
# PÁGINA DE INICIO
# =====================================

@app.route("/", methods=["GET", "POST"])
def inicio():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()

        if not nombre or len(nombre) > 150:
            return render_template(
                "inicio.html",
                error="Escribe un nombre válido."
            )

        session.clear()
        session["nombre"] = nombre

        return redirect(url_for("examen"))

    return render_template("inicio.html")


# =====================================
# PÁGINA DEL EXAMEN
# =====================================

@app.route("/examen", methods=["GET", "POST"])
def examen():
    if "nombre" not in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":

        aciertos = 0
        errores = 0

        for pregunta in preguntas:
            numero = str(pregunta["id"])
            respuesta_usuario = request.form.get(
                "pregunta_" + numero, ""
            )

            respuesta_correcta = pregunta["respuesta"]

            if pregunta["tipo"] == "completar":
                respuesta_usuario = normalizar(respuesta_usuario)
                respuesta_correcta = normalizar(respuesta_correcta)

            else:
                respuesta_usuario = respuesta_usuario.strip().lower()

            if respuesta_usuario == respuesta_correcta:
                aciertos += 1
            else:
                errores += 1

        # Calificación: cada error resta 0.2 puntos
        calificacion = max(0, 2.0 - (errores * 0.2))

        porcentaje = (aciertos / 20) * 100

        resultado = {
            "nombre": session["nombre"],
            "aciertos": aciertos,
            "errores": errores,
            "porcentaje": porcentaje,
            "calificacion": round(calificacion, 1)
        }

        session["resultado"] = resultado

        # Guardar resultado en Neon
        crear_tabla()

        with conectar_db() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO resultados
                    (nombre, aciertos, errores, porcentaje, calificacion)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    resultado["nombre"],
                    resultado["aciertos"],
                    resultado["errores"],
                    resultado["porcentaje"],
                    resultado["calificacion"]
                ))

        return redirect(url_for("resultado"))

    return render_template(
        "examen.html",
        preguntas=preguntas,
        nombre=session["nombre"]
    )


# =====================================
# PÁGINA DE RESULTADOS
# =====================================

@app.route("/resultado")
def resultado():
    if "resultado" not in session:
        return redirect(url_for("inicio"))

    datos = session["resultado"]

    return render_template(
        "resultado.html",
        resultado=datos
    )


# =====================================
# INICIAR APLICACIÓN
# =====================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
