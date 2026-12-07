# Control Multimodal para Videojuegos

Sistema de Interacción Humano-Computador (IHC) y accesibilidad que permite controlar un videojuego mediante visión por computador, gestos de la mano, reconocimiento de voz y simulación de teclado y ratón.

El proyecto nació como una interfaz para **Vampire Survivors** y se amplió para funcionar como un controlador general. La implementación actual utiliza **Guild Wars 2** como caso de estudio en Linux mediante Steam/Proton.

## Integrantes

| N.° | Integrante |
|---:|---|
| 1 | Silva Pino Jesus Francisco |
| 2 | Nombre del integrante 2 |
| 3 | Nombre del integrante 3 |
| 4 | Nombre del integrante 4 |
| 5 | Nombre del integrante 5 |

## Descripción

Las interfaces naturales de usuario permiten interactuar con un sistema sin depender exclusivamente de periféricos mecánicos. En un videojuego de acción, el movimiento continuo y las acciones puntuales suelen requerir distintos controles. Este sistema distribuye la interacción entre dos canales:

- La cámara detecta la posición y los gestos de la mano para controlar el cursor o el movimiento direccional.
- El micrófono recibe comandos de voz para ejecutar acciones discretas.
- Un módulo de salida convierte ambos tipos de entrada en eventos de teclado y ratón del sistema operativo.
- Un HUD muestra el modo activo, el gesto detectado, el estado de pausa y el último comando reconocido.

El sistema no accede a la memoria ni a la API interna del videojuego. Envía entradas simuladas como lo haría un teclado o un ratón convencional.

## Objetivos

- Diseñar una interfaz multimodal para mejorar la accesibilidad en videojuegos.
- Evaluar el control gestual para movimiento continuo.
- Evaluar el reconocimiento de voz para acciones discretas.
- Mantener un freno de seguridad para liberar inmediatamente las entradas.
- Probar la solución en Vampire Survivors y Guild Wars 2.
- Analizar las limitaciones de ejecutar el sistema con Steam/Proton en Linux.

## Arquitectura

```text
Camara web ──> OpenCV + MediaPipe Hands ──> src/gestos.py ──┐
                                                          ├──> AppState ──> game.py ──> teclado/raton
Microfono ──> Vosk / SpeechRecognition ──> src/voz.py ──────┘
                                      └──> src/nlu.py / Gemini (opcional)

src/main.py ──> ciclo de vida, HUD, cierre seguro y configuracion del juego
src/launcher.py ──> ejecutable, Steam/Proton y user_config.json
```

## Estructura Del Proyecto

```text
./
├── src/                    # Codigo principal de la aplicacion
│   ├── main.py
│   ├── config.py
│   ├── state.py
│   ├── gestos.py
│   ├── voz.py
│   ├── nlu.py
│   ├── launcher.py
│   └── game.py
├── tests/                  # Diagnosticos y pruebas de entrada
│   └── testvoz.py
├── scripts/                # Utilidades auxiliares
│   └── runandawait.py
├── assets/                 # Capturas y recursos de referencia
├── wheels/                 # Paquetes precompilados para Windows
├── requirements.txt
├── setup.sh / setup.bat
├── .env.example
└── README.md
```

## Componentes

| Archivo | Responsabilidad | Tecnología |
|---|---|---|
| `src/main.py` | Punto de entrada, argumentos, ciclo de vida y apagado seguro | `threading`, señales del sistema |
| `src/config.py` | Parámetros de cámara, interacción, juego y variables `.env` | Python |
| `src/state.py` | Estado compartido seguro entre cámara, voz y salida | `threading.Lock`, `Event` |
| `src/gestos.py` | Landmarks, suavizado, gestos, joystick virtual y HUD | OpenCV, MediaPipe Hands |
| `src/voz.py` | Captura, transcripción y respaldo de voz | Vosk, `sounddevice`, SpeechRecognition |
| `src/nlu.py` | Interpretación opcional de frases naturales | Gemini API |
| `src/launcher.py` | Configuración, detección y lanzamiento del juego | Steam, Proton, `psutil`, JSON |
| `src/game.py` | Traducción a teclado, ratón, capturas y comandos | PyAutoGUI, PyDirectInput |
| `setup.sh` / `setup.bat` | Instalación y verificación del entorno | Shell / Batch |
| `tests/testvoz.py` | Diagnóstico del micrófono y reconocimiento | Python |

## Modos De Interacción

### Modo Ratón

El dedo índice mueve el cursor dentro de una zona activa (ROI). El pellizco entre pulgar e índice mantiene el clic izquierdo y el pellizco entre pulgar y dedo medio ejecuta un clic derecho.

### Modo Joystick WASD

La inclinación de la mano activa `W`, `A`, `S` y `D`. Se admiten diagonales y una zona muerta central para evitar movimientos involuntarios. Es el modo recomendado para el movimiento de Guild Wars 2.

### Modo Joystick Flechas

Funciona igual que el modo WASD, pero utiliza las teclas direccionales configuradas.

### Modo Libre

Permite controlar el escritorio u otra aplicación sin abrir un juego automáticamente.

## Gestos Y Atajos

| Gesto o tecla | Acción |
|---|---|
| Mover el dedo índice | Mover cursor en modo ratón |
| Pellizco pulgar + índice | Clic izquierdo sostenido o salto en joystick |
| Pellizco pulgar + medio | Clic derecho |
| Inclinar la mano | Movimiento cardinal o diagonal |
| Palma abierta | Freno de seguridad: libera clics y teclas |
| `M` | Alternar ratón, WASD y flechas |
| `D` | Activar o desactivar arrastre |
| `P` | Pausar o reanudar el control gestual |
| `Q`, `X` o `Ctrl+C` | Cierre seguro |

## Comandos De Voz

El sistema intenta primero una coincidencia local rápida con tolerancia a errores fonéticos. Gemini es opcional y se utiliza para frases naturales no reconocidas localmente.

| Categoría | Comandos |
|---|---|
| Juego | `abrir juego`, `cerrar juego` |
| Modos | `modo ratón`, `modo teclado`, `modo flechas`, `cambiar modo` |
| Movimiento | `arriba`, `abajo`, `izquierda`, `derecha`, `mover`, `detener` |
| Guild Wars 2 | `saltar`, `esquivar`, `interactuar`, `habilidad 1` a `habilidad 5` |
| Acciones | `clic`, `clic derecho`, `doble clic`, `espacio`, `enter`, `escape`, `captura` |
| Sistema | `salir del programa` |

Las direcciones de voz respetan el modo activo. En modo WASD, `arriba` corresponde a `W`; en modo flechas, corresponde a la flecha arriba.

## Guild Wars 2 En Linux

Guild Wars 2 se ejecuta mediante Steam/Proton. El AppID utilizado es `1284210` y la aplicación abre el juego con:

```bash
steam -applaunch 1284210
```

La ruta utilizada durante las pruebas es:

```text
/media/jesus/Mis Archivos/Juegos/steamapps/common/Guild Wars 2/Gw2-64.exe
```

Configuración del juego:

```bash
venv/bin/python src/main.py --config
```

Selecciona la opción `1` e introduce la ruta del ejecutable. Para el movimiento se recomienda configurar `W`, `A`, `S`, `D`; para las acciones se utilizan por defecto `Espacio`, `F`, `V` y las teclas `1` a `5`.

Se recomienda utilizar Guild Wars 2 en modo ventana o ventana sin bordes. Las pruebas deben realizarse con el usuario presente, sin macros, combate automático, farmeo automático ni ejecución desatendida, respetando las reglas de ArenaNet.

## Instalación

### Linux, macOS o Git Bash

```bash
bash setup.sh --no-prompt
```

El instalador crea `venv`, instala las dependencias, genera `.env` y descarga el modelo español de Vosk.

En Linux, Vosk y `sounddevice` son el motor de voz principal. PyAudio queda opcional porque requiere las cabeceras de PortAudio para compilar el respaldo de Google Speech:

```bash
sudo apt-get install -y portaudio19-dev python3-tk
```

### Windows

```bat
setup.bat
```

Se recomienda Python 3.12. La versión de MediaPipe utilizada debe estar entre `0.10.15` y `0.10.x`.

## Ejecución

```bash
venv/bin/python src/main.py
```

Para cambiar el juego o activar Modo Libre:

```bash
venv/bin/python src/main.py --config
```

Si el panel se congela y `Ctrl+C` no llega a la terminal, abre otra terminal y ejecuta:

```bash
venv/bin/python src/main.py --stop
```

Este comando detiene únicamente el controlador y libera la cámara; no cierra Steam ni Guild Wars 2.

Para probar solo el reconocimiento de voz:

```bash
PYTHONPATH=src venv/bin/python tests/testvoz.py
```

## Configuración

La configuración personal se guarda en `user_config.json`, excluido del repositorio. Permite modificar la ruta, el modo de lanzamiento, el AppID de Steam, las teclas de movimiento y las acciones.

Las acciones predeterminadas para Guild Wars 2 son:

```json
{
  "jump": "space",
  "interact": "f",
  "dodge": "v",
  "skill_1": "1",
  "skill_2": "2",
  "skill_3": "3",
  "skill_4": "4",
  "skill_5": "5"
}
```

La resolución de cámara predeterminada es `640x480` a `30 FPS` para mantener la interfaz fluida junto con Proton. Puede modificarse en `.env`:

```env
CAMERA_WIDTH=640
CAMERA_HEIGHT=480
TARGET_FPS=30
```

Gemini es opcional:

```env
GEMINI_API_KEY=tu_clave
GEMINI_MODEL=auto
```

## Seguridad Y Estabilidad

- La palma abierta libera de inmediato clics y teclas mantenidas.
- `P` pausa el envío de eventos sin cerrar la cámara.
- `Q`, `X`, `Ctrl+C` y `src/main.py --stop` detienen el controlador.
- La ventana OpenCV se ejecuta en el hilo principal para evitar bloqueos al cambiar el foco con Proton.
- Las entradas se envían como teclado y ratón; no se accede a memoria ni APIs internas del juego.
- `screenshots/`, `.env`, `user_config.json`, `.controller.pid` y el entorno virtual no se suben al repositorio.

## Estado Del Proyecto

Implementado:

- Control gestual por cámara.
- Control de cursor, clics y joystick virtual.
- Reconocimiento offline con Vosk.
- Comandos de voz para Guild Wars 2.
- Configuración general para otros juegos.
- Lanzamiento mediante Steam/Proton.
- Cierre seguro y comando externo `--stop`.

Pendiente para la evaluación final:

- Realizar pruebas prolongadas dentro de Guild Wars 2.
- Medir precisión, latencia, errores y fatiga del usuario.
- Grabar la demostración del sistema.
- Completar los nombres de los cinco integrantes.
- Redactar las conclusiones con los resultados experimentales.

## Referencias

1. F. Zhang et al., “MediaPipe Hands: On-device real-time hand tracking”, arXiv:2006.10214, 2020.
2. G. Bradski, “The OpenCV Library”, Dr. Dobb’s Journal of Software Tools, 2000.
3. Alpha Cephei, “Vosk Offline Speech Recognition API”. https://alphacephei.com/vosk/
4. Google, “Gemini API documentation”. https://ai.google.dev/
5. Emilmrk, “VampSurvWithVoiceAndHandGesture”. https://github.com/Emilmrk/VampSurvWithVoiceAndHandGesture
