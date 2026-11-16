from pathlib import Path

# Identidad del club
NOMBRE_CLUB = "LOS ANGELES LAKERS"
LEMA_CLUB = "LAKE SHOW | NBA"
SUBTITULO = "Sistema oficial de gestión de socios"
ETIQUETA = "Socios | Cuotas | Actividades"

# Paleta Lakers: Negro, Violeta y Dorado
PRIMARIO = "#552583"         # Violeta Lakers: encabezado y botones
PRIMARIO_HOVER = "#7838B5"   # Violeta brillante al seleccionar fila o pasar el mouse
PANEL = "#FAFAFA"            # Negro carbón para paneles y menú lateral
FONDO = "#070709"            # Negro puro detrás de los paneles
TEXTO = "#FDB927"            # Dorado Lakers para todas las letras del sistema
TEXTO_CLARO = "#FFD56B"      # Dorado claro brillante para encabezados y botones
FILA_PAR = "#1D1626"         # Negro con reflejo violeta oscuro para rayado de tablas y bordes

# Colores de estado
ESTADO_ACTIVO = "#34D399"      # Verde esmeralda brillante
ESTADO_SUSPENDIDO = "#F87171"  # Rojo coral claro
ESTADO_VENCIDO = "#F87171"     # Rojo coral claro
ESTADO_PENDIENTE = "#FBBF24"   # Ámbar dorado brillante

# Fuentes
FUENTE_TITULO = ("Arial", 20, "bold")
FUENTE_GRANDE = ("Arial", 30, "bold")
FUENTE_SUBTITULO = ("Arial", 16, "bold")
FUENTE = ("Arial", 11)
FUENTE_NEGRITA = ("Arial", 11, "bold")
FUENTE_CHICA = ("Arial", 10)
FUENTE_MENU = ("Arial", 11, "bold")
FUENTE_TABLA = ("Arial", 10)

# Logo
RUTA_LOGO = Path(__file__).parent.parent / "logo.png"