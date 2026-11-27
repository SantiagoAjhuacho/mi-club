# Importamos sqlite3 (librería estándar de Python) para conectarnos y ejecutar consultas SQL sobre la base de datos local
import sqlite3
# Importamos date para convertir fechas entre objetos Python (date) y cadenas de texto ISO ('YYYY-MM-DD') en SQLite
from datetime import date
# Importamos las clases del modelo orientado a objetos para reconstruir instancias reales a partir de las filas SQL
from modelo.socio import Socio
from modelo.cuota import Cuota
from modelo.club import Club
from modelo.actividad import Actividad


def conectar(ruta):
    """Abre una conexión con el archivo SQLite en la ruta indicada; si el archivo no existe, SQLite lo crea."""
    conexion = sqlite3.connect(ruta)
    return conexion


def crear_tablas(conexion):
    """Ejecuta las sentencias DDL (CREATE TABLE IF NOT EXISTS) para crear las 6 tablas del sistema si aún no existen."""
    # Creamos un cursor, que es el objeto encargado de enviar y ejecutar las instrucciones SQL en la conexión
    cursor = conexion.cursor()

    # 1. Tabla principal 'socios': guarda datos personales, estado ('Activo'/'Suspendido'), rol ('socio'/'admin') y credenciales únicas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS socios (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_completo     TEXT NOT NULL,
            fecha_nacimiento    TEXT,
            tipo_identificacion TEXT,
            identificacion      TEXT,
            nacionalidad        TEXT,
            fecha_inscripcion   TEXT,
            estado              TEXT DEFAULT 'Activo',
            rol                 TEXT NOT NULL,
            usuario             TEXT UNIQUE NOT NULL,
            contrasenia         TEXT NOT NULL
        )
    """)

    # 2. Tabla 'cuotas': almacena las cuotas mensuales de cada socio; socio_id es clave foránea (relación 1 a muchos con socios)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cuotas (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            socio_id          INTEGER NOT NULL,
            periodo           TEXT NOT NULL,
            estado            TEXT DEFAULT 'Pendiente',
            fecha_vencimiento TEXT,
            FOREIGN KEY (socio_id) REFERENCES socios(id)
        )
    """)

    # 3. Tabla 'clubes': almacena la información institucional del club (nombre, descripción, ubicación, presidente y fundación)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clubes (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre          TEXT NOT NULL,
            descripcion     TEXT,
            ubicacion       TEXT,
            presidente      TEXT,
            fecha_fundacion TEXT
        )
    """)

    # 4. Tabla intermedia 'socio_club': resuelve la relación muchos-a-muchos (N:M) entre socios y clubes usando clave primaria compuesta
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS socio_club (
            socio_id INTEGER REFERENCES socios(id),
            club_id  INTEGER REFERENCES clubes(id),
            PRIMARY KEY (socio_id, club_id)
        )
    """)

    # 5. Tabla 'actividades': guarda las disciplinas deportivas ofrecidas por el club (vinculada mediante club_id)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS actividades (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre  TEXT NOT NULL,
            dia     TEXT,
            horario TEXT,
            club_id INTEGER,
            FOREIGN KEY (club_id) REFERENCES clubes(id)
        )
    """)

    # 6. Tabla intermedia 'socio_actividad': resuelve la relación muchos-a-muchos (N:M) entre socios y actividades deportivas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS socio_actividad (
            socio_id INTEGER,
            actividad_id INTEGER,
            PRIMARY KEY (socio_id, actividad_id),
            FOREIGN KEY (socio_id) REFERENCES socios(id),
            FOREIGN KEY (actividad_id) REFERENCES actividades(id)
        )
    """)

    # Confirmamos y guardamos permanentemente los cambios estructurales en el archivo de base de datos
    conexion.commit()


def guardar_socio(conexion, socio):
    """Inserta un objeto Socio en la tabla 'socios' usando marcadores '?' (consultas parametrizadas) para evitar inyección SQL."""
    cursor = conexion.cursor()
    try:
        cursor.execute("""
            INSERT INTO socios (nombre_completo, fecha_nacimiento, tipo_identificacion, identificacion, nacionalidad, fecha_inscripcion, estado, rol, usuario, contrasenia)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            socio.nombre_completo,
            socio.fecha_nacimiento.isoformat(),  # Convertimos el objeto date a texto 'YYYY-MM-DD'
            socio.get_tipo_identificacion(),
            socio.get_identificacion(),
            socio.get_nacionalidad(),
            socio.fecha_inscripcion.isoformat(),
            socio.estado,
            socio.rol,
            socio.get_usuario(),
            socio.get_contrasenia(),
        ))
        conexion.commit()
    except sqlite3.IntegrityError:
        # Capturamos el error si se intenta registrar un 'usuario' repetido (columna definida como UNIQUE)
        raise ValueError(f"El usuario '{socio.get_usuario()}' ya existe.")


def buscar_socio_por_usuario(conexion, usuario):
    """Consulta un socio por su nombre de usuario y reconstruye un objeto Socio completo (o devuelve None si no existe)."""
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT id, nombre_completo, fecha_nacimiento, tipo_identificacion,
               identificacion, nacionalidad, fecha_inscripcion, estado, rol,
               usuario, contrasenia
        FROM socios WHERE usuario = ?
    """, (usuario,))
    # fetchone() recupera una única tupla con los datos de la fila encontrada, o None si no hubo coincidencias
    fila = cursor.fetchone()
    if fila is None:
        return None

    # Desempaquetamos cada columna de la tupla en su variable correspondiente
    (_id, nombre_completo, fecha_nacimiento, tipo_identificacion,
     identificacion, nacionalidad, fecha_inscripcion, estado, rol,
     usuario, contrasenia) = fila

    # Instanciamos y retornamos el objeto Socio reconvirtiendo las fechas de texto ISO a objetos date
    return Socio(
        nombre_completo,
        date.fromisoformat(fecha_nacimiento),
        tipo_identificacion,
        identificacion,
        nacionalidad,
        date.fromisoformat(fecha_inscripcion),
        rol,
        estado,
        usuario,
        contrasenia,
    )


def guardar_cuota(conexion, usuario, cuota):
    """Busca el ID numérico del socio a partir de su usuario y registra una nueva cuota asociada a ese socio_id."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id FROM socios WHERE usuario = ?", (usuario,))
    fila = cursor.fetchone()
    if fila is None:
        raise ValueError("El socio no existe")
    socio_id = fila[0]

    cursor.execute("""
        INSERT INTO cuotas (socio_id, periodo, estado, fecha_vencimiento)
        VALUES (?, ?, ?, ?)
    """, (
        socio_id,
        cuota.periodo,
        cuota.get_estado(),
        cuota.fecha_de_vencimiento.isoformat(),
    ))
    conexion.commit()


def listar_cuotas_de_socio(conexion, usuario):
    """Obtiene todas las filas de la tabla 'cuotas' de un socio y las devuelve como una lista de objetos Cuota."""
    cursor = conexion.cursor()

    # Primero obtenemos el id interno del socio en la tabla 'socios'
    cursor.execute("SELECT id FROM socios WHERE usuario = ?", (usuario,))
    fila = cursor.fetchone()
    if fila is None:
        return []
    socio_id = fila[0]

    # Luego consultamos todas sus cuotas filtrando por la clave foránea socio_id
    cursor.execute(
        "SELECT periodo, estado, fecha_vencimiento FROM cuotas WHERE socio_id = ?",
        (socio_id,)
    )

    cuotas = []
    # fetchall() devuelve todas las filas resultantes; por cada una creamos una instancia de Cuota
    for periodo, estado, fecha_vencimiento in cursor.fetchall():
        cuota = Cuota(estado, date.fromisoformat(fecha_vencimiento), periodo)
        cuotas.append(cuota)
    return cuotas


def guardar_club(conexion, club):
    """Inserta el club en la tabla 'clubes' solo si todavía no existe ningún club guardado (evita duplicados)."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id FROM clubes LIMIT 1")
    if cursor.fetchone() is not None:
        return
    cursor.execute("""
        INSERT INTO clubes (nombre, descripcion, ubicacion, presidente, fecha_fundacion)
        VALUES (?, ?, ?, ?, ?)
    """, (
        club.nombre,
        club.descripcion,
        club.ubicacion,
        club.get_presidente(),
        club.get_fecha_fundacion().isoformat(),
    ))
    conexion.commit()


def guardar_actividad(conexion, actividad):
    """Guarda una actividad deportiva en la tabla 'actividades' vinculándola al ID del club principal."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id FROM clubes LIMIT 1")
    fila = cursor.fetchone()
    club_id = fila[0] if fila is not None else None

    cursor.execute("""
        INSERT INTO actividades (nombre, dia, horario, club_id)
        VALUES (?, ?, ?, ?)
    """, (actividad.nombre, actividad.dia, actividad.horario, club_id))
    conexion.commit()


def anotar_socio_actividad(conexion, usuario, nombre_actividad):
    """Inscribe a un socio en una actividad insertando ambos IDs en la tabla intermedia 'socio_actividad'."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id FROM socios WHERE usuario = ?", (usuario,))
    fila = cursor.fetchone()
    if fila is None:
        return "El socio no existe."
    socio_id = fila[0]

    cursor.execute("SELECT id FROM actividades WHERE nombre = ?", (nombre_actividad,))
    fila = cursor.fetchone()
    if fila is None:
        return f"La actividad {nombre_actividad} no existe."
    actividad_id = fila[0]

    # INSERT OR IGNORE ignora la inserción si el par (socio_id, actividad_id) ya existía previamente
    cursor.execute(
        "INSERT OR IGNORE INTO socio_actividad (socio_id, actividad_id) VALUES (?, ?)",
        (socio_id, actividad_id)
    )
    conexion.commit()
    return f"Te anotaste en {nombre_actividad}."


def desanotar_socio_actividad(conexion, usuario, nombre_actividad):
    """Da de baja a un socio de una actividad borrando su registro en la tabla intermedia 'socio_actividad'."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id FROM socios WHERE usuario = ?", (usuario,))
    fila = cursor.fetchone()
    if fila is None:
        return "El socio no existe."
    socio_id = fila[0]

    cursor.execute("SELECT id FROM actividades WHERE nombre = ?", (nombre_actividad,))
    fila = cursor.fetchone()
    if fila is None:
        return f"La actividad {nombre_actividad} no existe."
    actividad_id = fila[0]

    cursor.execute(
        "DELETE FROM socio_actividad WHERE socio_id = ? AND actividad_id = ?",
        (socio_id, actividad_id)
    )
    conexion.commit()
    return f"Te desanotaste de {nombre_actividad}."


def listar_actividades_de_socio(conexion, usuario):
    """Usa un doble JOIN entre actividades, socio_actividad y socios para obtener las actividades en las que está anotado el usuario."""
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT a.nombre, a.dia, a.horario
        FROM actividades a
        JOIN socio_actividad sa ON sa.actividad_id = a.id
        JOIN socios s ON s.id = sa.socio_id
        WHERE s.usuario = ?
    """, (usuario,))

    actividades = []
    for nombre, dia, horario in cursor.fetchall():
        actividades.append(Actividad(nombre, dia, horario))
    return actividades


def obtener_club(conexion):
    """Consulta el primer club registrado en la tabla 'clubes' y lo retorna como un objeto Club (o None)."""
    cursor = conexion.cursor()
    cursor.execute("SELECT nombre, descripcion, ubicacion, presidente, fecha_fundacion FROM clubes LIMIT 1")
    fila = cursor.fetchone()
    if fila is None:
        return None
    nombre, descripcion, ubicacion, presidente, fecha_fundacion = fila
    return Club(nombre, descripcion, ubicacion, presidente, date.fromisoformat(fecha_fundacion))


# ==========================================
#  SQLITE 1.3 - MODIFICACIONES Y BAJAS (UPDATE / DELETE)
# ==========================================

def actualizar_estado_cuota(conexion, usuario, periodo, nuevo_estado):
    """Ejecuta un UPDATE sobre la tabla 'cuotas' para cambiar el estado ('Pendiente', 'Pagada', 'Vencida') de un período."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id FROM socios WHERE usuario = ?", (usuario,))
    fila = cursor.fetchone()
    if fila is None:
        return "El socio no existe."
    socio_id = fila[0]

    cursor.execute("""
        UPDATE cuotas
        SET estado = ?
        WHERE socio_id = ? AND periodo = ?
    """, (nuevo_estado, socio_id, periodo))
    
    # cursor.rowcount indica cuántas filas fueron afectadas por el UPDATE; si es 0, la cuota no existía
    if cursor.rowcount == 0:
        return f"No se encontró la cuota del período '{periodo}'."
    
    conexion.commit()
    return f"Cuota del período '{periodo}' actualizada a '{nuevo_estado}'."


def cambiar_estado_socio(conexion, usuario, nuevo_estado):
    """Actualiza el campo 'estado' de un socio ('Activo' o 'Suspendido') en la tabla 'socios'."""
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE socios
        SET estado = ?
        WHERE usuario = ?
    """, (nuevo_estado, usuario))
    
    if cursor.rowcount == 0:
        return "El socio no existe."
        
    conexion.commit()
    return f"Estado del socio '{usuario}' cambiado a '{nuevo_estado}'."


def actualizar_contrasenia_socio(conexion, usuario, nueva_contrasenia):
    """Actualiza la contraseña de acceso de un socio específico mediante una sentencia UPDATE."""
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE socios
        SET contrasenia = ?
        WHERE usuario = ?
    """, (nueva_contrasenia, usuario))
    
    if cursor.rowcount == 0:
        return "El socio no existe."
        
    conexion.commit()
    return f"Contraseña actualizada para '{usuario}'."


def eliminar_socio(conexion, usuario):
    """Elimina físicamente un socio y sus registros asociados respetando el orden de integridad referencial."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id FROM socios WHERE usuario = ?", (usuario,))
    fila = cursor.fetchone()
    if fila is None:
        return "El socio no existe."
    socio_id = fila[0]

    # Primero borramos los registros hijos que dependen de socio_id y por último el registro padre en 'socios'
    cursor.execute("DELETE FROM socio_actividad WHERE socio_id = ?", (socio_id,))
    cursor.execute("DELETE FROM cuotas WHERE socio_id = ?", (socio_id,))
    cursor.execute("DELETE FROM socios WHERE id = ?", (socio_id,))
    
    conexion.commit()
    return f"Socio '{usuario}' y sus datos asociados fueron eliminados de la BD."


# ==========================================
#  SERVICIOS 2.2 - FUNCIONES DE APOYO EN BD
# ==========================================

def listar_socios(conexion):
    """Recupera todos los nombres de usuario registrados y construye una lista completa de objetos Socio."""
    cursor = conexion.cursor()
    cursor.execute("SELECT usuario FROM socios")
    usuarios = [fila[0] for fila in cursor.fetchall()]
    socios = []
    for usuario in usuarios:
        socio = buscar_socio_por_usuario(conexion, usuario)
        if socio is not None:
            socios.append(socio)
    return socios


def asociar_socio_club(conexion, usuario, nombre_club):
    """Crea la relación muchos-a-muchos entre un socio y un club dentro de la tabla intermedia 'socio_club'."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id FROM socios WHERE usuario = ?", (usuario,))
    fila_socio = cursor.fetchone()
    if fila_socio is None:
        return "El socio no existe."

    cursor.execute("SELECT id FROM clubes WHERE nombre = ?", (nombre_club,))
    fila_club = cursor.fetchone()
    if fila_club is None:
        return f"El club '{nombre_club}' no existe."

    cursor.execute(
        "INSERT OR IGNORE INTO socio_club (socio_id, club_id) VALUES (?, ?)",
        (fila_socio[0], fila_club[0]),
    )
    conexion.commit()
    return f"Socio '{usuario}' asociado a '{nombre_club}'."


def listar_clubes_de_socio(conexion, usuario):
    """Mediante un doble JOIN entre clubes, socio_club y socios, devuelve los objetos Club a los que pertenece el usuario."""
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT c.nombre, c.descripcion, c.ubicacion, c.presidente, c.fecha_fundacion
        FROM clubes c
        JOIN socio_club sc ON sc.club_id = c.id
        JOIN socios s ON s.id = sc.socio_id
        WHERE s.usuario = ?
    """, (usuario,))

    clubes = []
    for nombre, descripcion, ubicacion, presidente, fecha_fundacion in cursor.fetchall():
        clubes.append(
            Club(nombre, descripcion, ubicacion, presidente, date.fromisoformat(fecha_fundacion))
        )
    return clubes


def actualizar_estado_socio(conexion, usuario, nuevo_estado):
    """Función alias que llama a cambiar_estado_socio para mantener compatibilidad con servicio_socios.py."""
    return cambiar_estado_socio(conexion, usuario, nuevo_estado)


def pagar_cuota(conexion, usuario, periodo):
    """Función atajo que actualiza el estado de la cuota de un socio a 'Pagada' para el período indicado."""
    return actualizar_estado_cuota(conexion, usuario, periodo, "Pagada")