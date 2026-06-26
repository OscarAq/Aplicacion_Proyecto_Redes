"""Interfaz gráfica de la red post-desastre construida con Tkinter."""

from __future__ import annotations

import socket
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
from typing import Callable, Optional


class EmergencyGUI:
    """Ventana principal que muestra el historial y permite enviar alertas."""

    def __init__(self) -> None:
        # Creamos la ventana principal y le damos una identidad visual simple.
        self.root = tk.Tk()
        self.root.title("Red Post-Desastre")
        self.root.geometry("760x520")
        self.root.minsize(640, 420)
        self.root.configure(bg="#111827")

        # Estado interno para alternar entre operación real y modo emulación.
        self.modo_emulacion = False
        self._callback_envio: Optional[Callable[[str], None]] = None
        self._tarea_simulada: Optional[str] = None
        self._ip_local = self._obtener_ip_local()

        self._crear_interfaz()

        # Al cerrar la ventana detenemos el bucle de Tkinter de forma ordenada.
        self.root.protocol("WM_DELETE_WINDOW", self.cerrar)

    def _crear_interfaz(self) -> None:
        """Construye los componentes visuales de la ventana."""

        contenedor = tk.Frame(self.root, bg="#111827", padx=16, pady=16)
        contenedor.pack(fill="both", expand=True)

        titulo = tk.Label(
            contenedor,
            text="Red Post-Desastre",
            fg="#F9FAFB",
            bg="#111827",
            font=("Arial", 20, "bold"),
        )
        titulo.pack(anchor="w", pady=(0, 12))

        self.etiqueta_estado = tk.Label(
            contenedor,
            text="Estado: listo para operar",
            fg="#9CA3AF",
            bg="#111827",
            font=("Arial", 10),
        )
        self.etiqueta_estado.pack(anchor="w", pady=(0, 8))

        panel_botones = tk.Frame(contenedor, bg="#111827")
        panel_botones.pack(fill="x", pady=(0, 10))

        boton_informacion = tk.Button(
            panel_botones,
            text="¿Qué hace esta red?",
            command=self.mostrar_informacion_red,
            bg="#374151",
            fg="#FFFFFF",
            activebackground="#4B5563",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=12,
            pady=8,
            font=("Arial", 10, "bold"),
        )
        boton_informacion.pack(side="left", padx=(0, 8))

        boton_estado = tk.Button(
            panel_botones,
            text="Mostrar estado",
            command=self.mostrar_estado,
            bg="#374151",
            fg="#FFFFFF",
            activebackground="#4B5563",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=12,
            pady=8,
            font=("Arial", 10, "bold"),
        )
        boton_estado.pack(side="left", padx=(0, 8))

        boton_emulacion = tk.Button(
            panel_botones,
            text="Modo Emulación",
            command=self.activar_modo_emulacion_manual,
            bg="#374151",
            fg="#FFFFFF",
            activebackground="#4B5563",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=12,
            pady=8,
            font=("Arial", 10, "bold"),
        )
        boton_emulacion.pack(side="left", padx=(0, 8))

        boton_limpiar = tk.Button(
            panel_botones,
            text="Limpiar historial",
            command=self.limpiar_historial,
            bg="#374151",
            fg="#FFFFFF",
            activebackground="#4B5563",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=12,
            pady=8,
            font=("Arial", 10, "bold"),
        )
        boton_limpiar.pack(side="left")

        # Área de historial para mostrar mensajes recibidos y enviados.
        self.historial = ScrolledText(
            contenedor,
            height=18,
            wrap="word",
            font=("Arial", 11),
            bg="#0F172A",
            fg="#E5E7EB",
            insertbackground="#E5E7EB",
            relief="flat",
            padx=10,
            pady=10,
        )
        self.historial.pack(fill="both", expand=True)
        self.historial.configure(state="disabled")

        entrada_frame = tk.Frame(contenedor, bg="#111827")
        entrada_frame.pack(fill="x", pady=(12, 0))

        self.entrada = tk.Entry(
            entrada_frame,
            font=("Arial", 12),
            bg="#1F2937",
            fg="#F9FAFB",
            insertbackground="#F9FAFB",
            relief="flat",
        )
        self.entrada.pack(side="left", fill="x", expand=True, ipady=8)
        self.entrada.bind("<Return>", self._manejar_envio)

        boton = tk.Button(
            entrada_frame,
            text="Enviar Alerta",
            command=self._manejar_envio,
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=14,
            pady=8,
            font=("Arial", 10, "bold"),
        )
        boton.pack(side="left", padx=(10, 0))

    def set_send_callback(self, callback: Callable[[str], None]) -> None:
        """Registra la función que enviará mensajes por red o por emulación."""

        self._callback_envio = callback

    def recibir_mensaje(self, ip_remitente: str, mensaje: str) -> None:
        """Recibe mensajes desde otros hilos y los agenda de forma segura en Tkinter."""

        self.root.after(0, self._agregar_mensaje, ip_remitente, mensaje)

    def activar_modo_emulacion(self, motivo: str = "") -> None:
        """Activa el modo emulación y arranca los mensajes simulados cada 15 segundos."""

        self.modo_emulacion = True
        if motivo:
            self._agregar_sistema(f"Modo Emulación activado: {motivo}")
        else:
            self._agregar_sistema("Modo Emulación activado.")

        self.etiqueta_estado.configure(text="Estado: emulación visual activa")

        # Programamos la primera inyección simulada para demostrar el flujo de datos.
        if self._tarea_simulada is None:
            self._programar_mensaje_simulado()

    def activar_modo_emulacion_manual(self) -> None:
        """Activa la emulación de forma manual y explica qué hace este botón."""

        self.activar_modo_emulacion("Activado manualmente desde la interfaz.")
        self._agregar_sistema(
            "Botón 'Modo Emulación': fuerza la simulación visual cuando la red real no está disponible."
        )

    def mostrar_informacion_red(self) -> None:
        """Explica en el historial qué hace cada botón principal de la interfaz."""

        self._agregar_sistema(
            "Botón 'Enviar Alerta': toma el texto escrito y lo transmite por broadcast o lo simula."
        )
        self._agregar_sistema(
            "Botón 'Mostrar estado': indica si la app está conectada o en emulación visual."
        )
        self._agregar_sistema(
            "Botón 'Modo Emulación': activa mensajes ficticios si la red física falla."
        )
        self._agregar_sistema(
            "Botón 'Limpiar historial': borra la conversación visible sin cerrar la aplicación."
        )

    def mostrar_estado(self) -> None:
        """Muestra el estado actual de la red y el modo de funcionamiento en el historial."""

        estado = "emulación" if self.modo_emulacion else "red activa"
        self._agregar_sistema(f"Estado actual: {estado}. IP local detectada: {self._ip_local}.")

    def limpiar_historial(self) -> None:
        """Limpia el área de historial sin afectar la entrada de texto."""

        self.historial.configure(state="normal")
        self.historial.delete("1.0", tk.END)
        self.historial.configure(state="disabled")
        self._agregar_sistema("Historial limpiado. La entrada de texto sigue disponible para escribir.")

    def _programar_mensaje_simulado(self) -> None:
        """Agenda el siguiente mensaje ficticio para la demostración visual."""

        self._tarea_simulada = self.root.after(15000, self._inyectar_mensaje_simulado)

    def _inyectar_mensaje_simulado(self) -> None:
        """Inserta un mensaje ficticio de rescate para ilustrar el intercambio de datos."""

        self._agregar_mensaje("10.0.0.99", "(Simulación) Nodo de rescate activo")
        self._programar_mensaje_simulado()

    def _obtener_ip_local(self) -> str:
        """Intenta obtener la IP local real; si falla, usa localhost como respaldo."""

        socket_local = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # No se envía tráfico real; solo se usa el sistema de rutas para descubrir la IP.
            socket_local.connect(("8.8.8.8", 80))
            return socket_local.getsockname()[0]
        except OSError:
            return "127.0.0.1"
        finally:
            socket_local.close()

    def _manejar_envio(self, event: Optional[object] = None) -> Optional[str]:
        """Valida el texto, lo muestra localmente y lo entrega a la capa de red."""

        mensaje = self.entrada.get().strip()
        if not mensaje:
            return "break"

        # Recomendación de 140 caracteres: recortamos para evitar mensajes demasiado largos.
        if len(mensaje) > 140:
            mensaje = mensaje[:140]

        self.entrada.delete(0, tk.END)

        # Mostramos el mensaje localmente para que el usuario vea confirmación inmediata.
        self._agregar_mensaje(self._ip_local, mensaje)

        if self._callback_envio is not None:
            try:
                self._callback_envio(mensaje)
            except OSError as exc:
                # Si el envío falla, cambiamos a emulación sin cerrar la aplicación.
                self.activar_modo_emulacion(str(exc))
            except RuntimeError as exc:
                self.activar_modo_emulacion(str(exc))

        return "break"

    def _agregar_sistema(self, texto: str) -> None:
        """Escribe un mensaje del sistema dentro del historial de chat."""

        self._escribir_historial(f"[Sistema]: {texto}\n")

    def _agregar_mensaje(self, ip_remitente: str, mensaje: str) -> None:
        """Inserta una línea de historial con el formato solicitado por el usuario."""

        self._escribir_historial(f"[{ip_remitente}]: {mensaje}\n")

    def _escribir_historial(self, linea: str) -> None:
        """Habilita temporalmente el área de texto para poder insertar contenido."""

        self.historial.configure(state="normal")
        self.historial.insert(tk.END, linea)
        self.historial.see(tk.END)
        self.historial.configure(state="disabled")

    def mostrar_error(self, titulo: str, mensaje: str) -> None:
        """Muestra un cuadro de diálogo simple cuando ocurre un problema visible."""

        messagebox.showerror(titulo, mensaje)

    def cerrar(self) -> None:
        """Cancela tareas programadas y cierra la ventana principal."""

        if self._tarea_simulada is not None:
            try:
                self.root.after_cancel(self._tarea_simulada)
            except tk.TclError:
                pass
            self._tarea_simulada = None
        self.root.destroy()

    def ejecutar(self) -> None:
        """Inicia el bucle principal de Tkinter."""

        self.root.mainloop()
