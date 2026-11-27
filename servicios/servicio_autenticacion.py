# Importamos Path de pathlib para construir la ruta hacia el archivo de base de datos de forma multiplataforma
from pathlib import Path
# Importamos las funciones de acceso a datos necesarias para abrir la conexión y buscar al usuario en SQLite
from base_datos.base_datoss import conectar, buscar_socio_por_usuario

# Definimos la ruta absoluta hacia 'club.db' subiendo dos niveles (.parent.parent) desde la carpeta 'servicios/'
RUTA_DB = Path(__file__).parent.parent / "club.db"


def autenticar(usuario, contrasenia):
    """Valida credenciales contra la base de datos SQLite y devuelve el objeto Socio si son correctas, o None si fallan."""
    # Abrimos una conexión con la base de datos club.db
    conexion = conectar(str(RUTA_DB))
    try:
        # Consultamos en la tabla 'socios' si existe un registro con ese nombre de usuario
        socio = buscar_socio_por_usuario(conexion, usuario)
    finally:
        # El bloque finally garantiza que la conexión con SQLite se cierre siempre, ocurra o no un error
        conexion.close()

    # Si no existe ningún socio registrado con ese usuario, retornamos None (fallo de autenticación)
    if socio is None:
        return None

    # Delegamos al método iniciar_sesion() del objeto Socio la comparación segura de usuario y contraseña
    if socio.iniciar_sesion(usuario, contrasenia):
        return socio

    # Si el usuario existe pero la contraseña ingresada no coincide, retornamos None
    return None