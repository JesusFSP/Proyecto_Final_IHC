"""
    Punto de entrada principal para el control de juegos de PC con gestos y voz.
"""
import argparse
import os
import threading
import signal

from state import app_state
from gestos import reconocer_gestos, inicializar_camara
from launcher import verificar_o_configurar_juego
from game import controlar_juego_loop, set_mouse_up, release_all_keys

PID_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    ".controller.pid",
)


def _limpiar_pid():
    try:
        with open(PID_FILE, "r", encoding="ascii") as f:
            pid_guardado = int(f.read().strip())
        if pid_guardado == os.getpid():
            os.remove(PID_FILE)
    except (FileNotFoundError, ValueError, OSError):
        pass


def _detener_instancia():
    try:
        with open(PID_FILE, "r", encoding="ascii") as f:
            pid = int(f.read().strip())
        if pid == os.getpid():
            return
        os.kill(pid, signal.SIGTERM)
        print(f"[SISTEMA] Senal de cierre enviada al controlador (PID {pid}).")
    except FileNotFoundError:
        print("[SISTEMA] No hay una instancia activa registrada.")
    except ProcessLookupError:
        try:
            os.remove(PID_FILE)
        except OSError:
            pass
        print("[SISTEMA] Se elimino un registro antiguo del controlador.")
    except (ValueError, PermissionError, OSError) as e:
        print(f"[SISTEMA] No se pudo detener la instancia: {e}")


def signal_handler(sig, frame):
    """Manejo de interrupción con Ctrl+C."""
    if app_state.stop_event.is_set():
        return
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    print("\n[SISTEMA] Ctrl+C detectado. Deteniendo todos los servicios...")
    app_state.stop_event.set()


def banner_inicio():
    print("=" * 68)
    print("     CONTROL HÍBRIDO (GESTOS + VOZ) - JUEGOS DE PC     ")
    print("=" * 68)
    print(" [FORMAS DE SALIR SIN VOZ]")
    print("   * Presiona 'q' sobre la ventana de la cámara.")
    print("   * Cierra la ventana de la cámara con la [X].")
    print("   * Presiona Ctrl+C en esta consola.")
    print("\n [GESTOS Y ATAJOS EN VENTANA]")
    print("   * Tecla 'm': Alterna entre Modo MOUSE y Modo JOYSTICK (WASD / Flechas).")
    print("   * Tecla 'd': Activa/desactiva Modo Arrastre manual.")
    print("   * Tecla 'p': Pausa/Reanuda temporalmente el control gestual.")
    print("   * Mover índice (Modo Mouse): Desplaza el cursor.")
    print("   * Pellizco Pulgar + Índice: Clic izquierdo / Arrastrar (Espacio en Joystick).")
    print("   * Pellizco Pulgar + Medio: Clic derecho.")
    print("   * Palma Abierta (5 dedos): Parada de seguridad (suelta clics y teclas).")
    print("\n [COMANDOS DE VOZ]")
    print("   * 'abrir juego' / 'cerrar juego'")
    print("   * 'modo raton' / 'modo teclado' / 'modo flechas' / 'cambiar modo'")
    print("   * 'arriba' / 'abajo' / 'izquierda' / 'derecha' (según el modo activo)")
    print("   * 'saltar' / 'esquivar' / 'interactuar'")
    print("   * 'mover' (arrastre continuo) / 'detener'")
    print("   * 'clic' / 'clic derecho' / 'doble clic' / 'espacio' / 'enter' / 'escape' / 'captura'")
    print("   * 'salir del programa'")
    print("=" * 68)


def main():
    parser = argparse.ArgumentParser(description="Control por gestos y voz")
    parser.add_argument(
        "--config",
        action="store_true",
        help="Abre el menú para elegir o cambiar la ruta del juego al iniciar"
    )
    parser.add_argument(
        "--stop",
        action="store_true",
        help="Detiene una instancia del controlador que siga ejecutándose"
    )
    args = parser.parse_args()

    if args.stop:
        _detener_instancia()
        return

    signal.signal(signal.SIGINT, signal_handler)

    if not verificar_o_configurar_juego(forzar_menu=args.config):
        print("[SISTEMA] Inicio cancelado.")
        return

    app_state.stop_event.clear()
    app_state.camera_ready.clear()
    app_state.camera_failed.clear()
    with open(PID_FILE, "w", encoding="ascii") as f:
        f.write(str(os.getpid()))
    banner_inicio()

    print("[SISTEMA] Iniciando hilos de procesamiento...")
    # HighGUI debe ejecutarse en el hilo principal para evitar congelamientos
    # al cambiar el foco entre la ventana de OpenCV y Proton.
    cap = inicializar_camara()
    if cap is None:
        app_state.stop_event.set()
        print("[SISTEMA] Inicio cancelado porque no se pudo abrir la camara.")
        print("[SISTEMA] Libera la camara de otras aplicaciones y vuelve a intentarlo.")
        _limpiar_pid()
        return

    voz_thread = threading.Thread(target=controlar_juego_loop, name="HiloVoz", daemon=True)
    voz_thread.start()

    try:
        reconocer_gestos(camara=cap)
    except KeyboardInterrupt:
        print("\n[SISTEMA] Interrupción por teclado (Ctrl+C).")
    finally:
        app_state.stop_event.set()
        set_mouse_up()
        release_all_keys()
        print("[SISTEMA] Finalizando hilo de voz...")
        voz_thread.join(timeout=2.0)
        _limpiar_pid()
        print("[SISTEMA] Programa terminado correctamente.")


if __name__ == "__main__":
    main()
