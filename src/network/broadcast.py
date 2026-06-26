"""Capa de red UDP por difusión para la aplicación de emergencia."""

from __future__ import annotations

import socket
import threading
from typing import Callable, Optional


class MeshNetwork:
    """Gestiona envío y recepción de mensajes UDP por broadcast.

    La clase intenta enlazar un socket UDP al puerto 5005. Si el enlace falla,
    se lanza una excepción para que la capa superior pueda activar el modo
    emulación sin cerrar la aplicación.
    """

    def __init__(
        self,
        message_callback: Callable[[str, str], None],
        port: int = 5005,
        broadcast_ip: str = "255.255.255.255",
    ) -> None:
        # Guardamos la función de callback para entregar mensajes recibidos a la UI.
        self.message_callback = message_callback
        self.port = port
        self.broadcast_ip = broadcast_ip
        self._socket: Optional[socket.socket] = None
        self._listener_thread: Optional[threading.Thread] = None
        self._running = False

        try:
            # Creamos un socket UDP para difundir mensajes a toda la red local.
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            # El timeout evita que el hilo quede bloqueado para siempre en recvfrom().
            self._socket.settimeout(1.0)
            self._socket.bind(("", self.port))
            self._running = True
            self._iniciar_escucha()
        except OSError:
            # Si el bind falla, liberamos cualquier recurso abierto y propagamos el error.
            self.close()
            raise

    def _iniciar_escucha(self) -> None:
        """Arranca un hilo daemon que escucha mensajes entrantes sin bloquear la UI."""

        self._listener_thread = threading.Thread(
            target=self._escuchar_mensajes,
            daemon=True,
            name="MeshNetworkListener",
        )
        self._listener_thread.start()

    def _escuchar_mensajes(self) -> None:
        """Bucle de recepción que entrega los datos al callback configurado."""

        if self._socket is None:
            return

        while self._running:
            try:
                datos, direccion = self._socket.recvfrom(4096)
                ip_remitente = direccion[0]
                mensaje = datos.decode("utf-8", errors="replace")
                # Entregamos el mensaje recibido a la interfaz gráfica.
                self.message_callback(ip_remitente, mensaje)
            except socket.timeout:
                # El timeout se usa solo para revisar periódicamente la bandera _running.
                continue
            except OSError:
                # Cuando el socket se cierra, el hilo termina de forma limpia.
                break

    def send_message(self, payload: str) -> None:
        """Codifica el texto en UTF-8 y lo envía por broadcast UDP."""

        if not self._running or self._socket is None:
            raise RuntimeError("La red no está disponible para enviar mensajes.")

        mensaje_bytes = payload.encode("utf-8")
        self._socket.sendto(mensaje_bytes, (self.broadcast_ip, self.port))

    def close(self) -> None:
        """Cierra el socket y detiene el hilo de escucha."""

        self._running = False
        if self._socket is not None:
            try:
                self._socket.close()
            finally:
                self._socket = None
