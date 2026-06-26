"""Punto de entrada principal de la aplicación de mensajería P2P offline."""

from __future__ import annotations

import os
import sys
from typing import Optional


# Aseguramos que la carpeta src esté disponible para importaciones locales al ejecutar main.py.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from network.broadcast import MeshNetwork
from ui.gui import EmergencyGUI


def main() -> None:
    """Orquesta la UI y la red, con fallback automático a modo emulación."""

    gui = EmergencyGUI()
    red: Optional[MeshNetwork] = None

    try:
        # La red entrega mensajes entrantes directamente a la interfaz gráfica.
        red = MeshNetwork(message_callback=gui.recibir_mensaje)

        # La UI envía sus alertas a la capa de red real.
        gui.set_send_callback(red.send_message)
        gui._agregar_sistema("Red UDP activa. Mensajería en modo broadcast.")
    except OSError as exc:
        # Si el bind falla, activamos la emulación visual sin cerrar la aplicación.
        gui.activar_modo_emulacion(str(exc))

        # En modo emulación, el envío local ya se refleja en pantalla y no requiere red.
        gui.set_send_callback(lambda _mensaje: None)

    try:
        gui.ejecutar()
    finally:
        if red is not None:
            red.close()


if __name__ == "__main__":
    main()
