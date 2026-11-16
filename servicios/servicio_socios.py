from datetime import date, timedelta
from pathlib import Path
from base_datos.base_datoss import (
    actualizar_estado_socio,
    buscar_socio_por_usuario,
    conectar,
    guardar_socio,
    listar_clubes_de_socio as listar_clubes_en_bd,
    listar_socios as listar_socios_en_bd,
)
from modelo.socio import Socio

RUTA_DB = Path(__file__).parent.parent / "club.db"


def obtener_socio(usuario):
    """Devuelve el objeto Socio o None si no existe."""
    conexion = conectar(str(RUTA_DB))
    try:
        return buscar_socio_por_usuario(conexion, usuario)
    finally:
        conexion.close()


def listar_socios():
    """Devuelve la lista completa de socios."""
    conexion = conectar(str(RUTA_DB))
    try:
        return listar_socios_en_bd(conexion)
    finally:
        conexion.close()


def listar_clubes_de_socio(usuario):
    """Devuelve la lista de clubes a los que pertenece el socio."""
    conexion = conectar(str(RUTA_DB))
    try:
        return listar_clubes_en_bd(conexion, usuario)
    finally:
        conexion.close()


def registrar_socio(nombre, edad, tipo_identificacion, identificacion, nacionalidad, usuario, contrasenia):
    """Valida los datos y guarda un nuevo socio Activo en la base."""
    nombre_limpio = (nombre or "").strip()
    usuario_limpio = (usuario or "").strip()
    identificacion_limpia = (identificacion or "").strip()

    if not nombre_limpio or not usuario_limpio or not contrasenia or not identificacion_limpia:
        raise ValueError("Completá todos los campos obligatorios.")

    try:
        edad_num = int(edad)
    except (TypeError, ValueError):
        raise ValueError("La edad debe ser un número entero.")

    if edad_num < 0:
        raise ValueError("La edad no puede ser negativa.")

    tipo_id_limpio = (tipo_identificacion or "").strip() or None
    nacionalidad_limpia = (nacionalidad or "").strip() or None
    fecha_nac = date.today() - timedelta(days=edad_num * 365)

    socio = Socio(
        nombre_limpio,
        fecha_nac,
        tipo_id_limpio,
        identificacion_limpia,
        nacionalidad_limpia,
        date.today(),
        "socio",
        "Activo",
        usuario_limpio,
        contrasenia,
    )

    if not socio.validar_identificacion():
        raise ValueError("La identificación no puede estar vacía.")

    conexion = conectar(str(RUTA_DB))
    try:
        guardar_socio(conexion, socio)
    finally:
        conexion.close()

    return socio


def suspender_socio(usuario):
    """Cambia el estado de un socio Activo a Suspendido."""
    conexion = conectar(str(RUTA_DB))
    try:
        socio = buscar_socio_por_usuario(conexion, usuario)
        if socio is None:
            return "El socio no existe."
        if socio.estado == "Suspendido":
            return "El socio ya se encuentra suspendido."
        actualizar_estado_socio(conexion, usuario, "Suspendido")
        return f"El socio {usuario} fue suspendido."
    finally:
        conexion.close()


def reactivar_socio(usuario):
    """Cambia el estado de un socio Suspendido a Activo."""
    conexion = conectar(str(RUTA_DB))
    try:
        socio = buscar_socio_por_usuario(conexion, usuario)
        if socio is None:
            return "El socio no existe."
        if socio.estado != "Suspendido":
            return "El socio no necesita reactivación."
        actualizar_estado_socio(conexion, usuario, "Activo")
        return f"El socio {usuario} fue reactivado."
    finally:
        conexion.close()