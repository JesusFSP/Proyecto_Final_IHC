"""
Configuración global del sistema de control por gestos y voz.
"""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _cargar_env_local(ruta_env: str = ".env"):
    """Carga variables desde .env sin requerir dependencias externas."""
    if not os.path.exists(ruta_env):
        return
    try:
        with open(ruta_env, "r", encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if not linea or linea.startswith("#") or "=" not in linea:
                    continue
                clave, valor = linea.split("=", 1)
                clave = clave.strip()
                valor = valor.strip().strip('"').strip("'")
                if clave and clave not in os.environ:
                    os.environ[clave] = valor
    except Exception:
        pass


_cargar_env_local(os.path.join(PROJECT_ROOT, ".env"))

# ==========================================
# CONFIGURACIÓN DE LA CÁMARA (LOGITECH PRO)
# ==========================================
CAMERA_INDEX = int(os.environ.get("CAMERA_INDEX", 0))
# 640x480@30 keeps the gesture HUD responsive while a Proton game is running.
CAMERA_WIDTH = int(os.environ.get("CAMERA_WIDTH", 640))
CAMERA_HEIGHT = int(os.environ.get("CAMERA_HEIGHT", 480))
TARGET_FPS = int(os.environ.get("TARGET_FPS", 30))

# En Windows, usar backend DirectShow para habilitar 60 FPS reales y menor latencia
USE_DSHOW = sys.platform.startswith("win")

# ==========================================
# CONFIGURACIÓN DE INTERACCIÓN Y GESTOS
# ==========================================
# Modo de control inicial: "mouse" (cursor + pellizco) o "wasd" / "arrows" (joystick virtual)
DEFAULT_CONTROL_MODE = "mouse"

# Factor de suavizado exponencial (0.0 a 1.0)
# Valores entre 0.2 y 0.35 eliminan el temblor (jitter) sin generar retraso molesto
SMOOTHING_ALPHA = 0.30

# Zona Activa de Interacción (ROI) en porcentajes (0.0 a 1.0)
# Permite alcanzar toda la pantalla sin extender el brazo hasta los límites de la cámara
ROI_MARGIN_X = 0.15  # 15% de margen izquierdo y derecho
ROI_MARGIN_Y = 0.20  # 20% de margen superior e inferior

# Umbral de pellizco (Pinch to click / drag)
# Normalizado con respecto al tamaño aparente de la mano (distancia muñeca -> base dedo medio)
PINCH_THRESHOLD_RATIO = 0.32

# Radio de zona muerta para el modo Joystick Virtual (fracción del alto de pantalla de cámara)
JOYSTICK_DEADZONE_RATIO = 0.12

# Duración (segundos) que se mantiene pulsada una tecla al decir "arriba/abajo/izquierda/derecha"
VOICE_KEY_HOLD_SECONDS = 0.35

# MediaPipe Hands
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.7

# ==========================================
# CONFIGURACIÓN DE JUEGO Y COMANDOS
# ==========================================
USER_CONFIG_FILE = os.path.join(PROJECT_ROOT, "user_config.json")
SCREENSHOTS_DIR = os.path.join(PROJECT_ROOT, "screenshots")
DEFAULT_GAME_PATH_WIN = r"C:\Program Files (x86)\Steam\steamapps\common\Guild Wars 2\Gw2-64.exe"
DEFAULT_GAME_PATH_LINUX = os.path.expanduser(
    os.environ.get(
        "GAME_PATH_LINUX",
        "/media/jesus/Mis Archivos/Juegos/steamapps/common/Guild Wars 2/Gw2-64.exe",
    )
)
GAME_PATH = os.environ.get(
    "GAME_PATH",
    DEFAULT_GAME_PATH_WIN if sys.platform.startswith("win") else DEFAULT_GAME_PATH_LINUX,
)
PROCESS_NAME = os.path.basename(GAME_PATH)
STEAM_APP_ID = os.environ.get("STEAM_APP_ID", "1284210")
STEAM_LIBRARY_ROOT = os.environ.get("STEAM_LIBRARY_ROOT", "/media/jesus/Mis Archivos/Juegos")
LAUNCH_MODE = os.environ.get("LAUNCH_MODE", "auto")

# Acciones de Guild Wars 2. Se pueden reemplazar desde user_config.json.
DEFAULT_ACTION_KEYS = {
    "jump": "space",
    "interact": "f",
    "dodge": "v",
    "skill_1": "1",
    "skill_2": "2",
    "skill_3": "3",
    "skill_4": "4",
    "skill_5": "5",
}
DEFAULT_MOVEMENT_KEYS = {
    "wasd": {"up": "w", "down": "s", "left": "a", "right": "d"},
    "arrows": {"up": "up", "down": "down", "left": "left", "right": "right"},
}

# ==========================================
# MOTOR DE ENTRADA (Simulación de teclado/ratón)
# ==========================================
# PyDirectInput es preferible para juegos en Windows (DirectX)
PREFER_PYDIRECTINPUT = True

# ==========================================
# NLU NATURAL CON GEMINI API (.env)
# ==========================================
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "auto").strip()
GEMINI_TIMEOUT_SECONDS = float(os.environ.get("GEMINI_TIMEOUT_SECONDS", 2.5))
GEMINI_COOLDOWN_SECONDS = float(os.environ.get("GEMINI_COOLDOWN_SECONDS", 60.0))
