# Importamos Path para ubicar el archivo club.db en la carpeta raíz del proyecto
from pathlib import Path
# Importamos las funciones de base de datos, usando un alias (pagar_cuota_en_bd) para no chocar con el nombre de la función local
from base_datos.base_datoss import (
    conectar,
    listar_cuotas_de_socio,
    pagar_cuota as pagar_cuota_en_bd,
)

# Apuntamos al archivo 'club.db' ubicado en la raíz del proyecto
RUTA_DB = Path(__file__).parent.parent / "club.db"


def listar_cuotas(usuario):
    """Abre conexión con SQLite, recupera todas las cuotas del socio indicado y devuelve una lista de objetos Cuota."""
    conexion = conectar(str(RUTA_DB))
    try:
        # Llamamos a la consulta SQL que trae las cuotas vinculadas al ID del socio
        return listar_cuotas_de_socio(conexion, usuario)
    finally:
        # Cerramos la conexión para evitar bloqueos en el archivo de base de datos
        conexion.close()


def pagar_cuota(usuario, periodo):
    """Registra en SQLite el pago de una cuota específica (por período) y devuelve un mensaje de confirmación para la interfaz."""
    conexion = conectar(str(RUTA_DB))
    try:
        # Ejecuta el UPDATE en la tabla 'cuotas' cambiando el estado del período seleccionado a 'Pagada'
        return pagar_cuota_en_bd(conexion, usuario, periodo)
    finally:
        # Garantizamos el cierre de la conexión tras confirmar la operación
        conexion.close()