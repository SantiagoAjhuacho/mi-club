from pathlib import Path
from base_datos.base_datoss import conectar, buscar_socio_por_usuario

RUTA_DB = Path(__file__).parent.parent / "club.db"


def autenticar(usuario, contrasenia):
    """Valida credenciales contra la BD y devuelve el Socio o None."""
    conexion = conectar(str(RUTA_DB))
    try:
        socio = buscar_socio_por_usuario(conexion, usuario)
    finally:
        conexion.close()

    if socio is None:
        return None

    if socio.iniciar_sesion(usuario, contrasenia):
        return socio

    return None