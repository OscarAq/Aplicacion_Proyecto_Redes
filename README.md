# Sistema de Mensajería P2P de Emergencia Offline

Este proyecto implementa una aplicación de mensajería por difusión UDP pensada para escenarios post-desastre, donde no existe conexión a Internet ni servidores centrales.

La aplicación usa exclusivamente la biblioteca estándar de Python 3 y se apoya en `socket`, `threading` y `tkinter`.

## Objetivo

El sistema permite escribir alertas, enviarlas por broadcast a la red local y mostrar en pantalla los mensajes recibidos. Si la red no puede inicializarse, la aplicación no se cierra: entra automáticamente en modo emulación para demostrar visualmente el flujo de mensajes.

## Estructura del proyecto

```text
src/
├── main.py
├── network/
│   └── broadcast.py
└── ui/
    └── gui.py
```

## Qué hace cada archivo

### `src/main.py`

Es el orquestador principal. Crea la interfaz gráfica y la capa de red, conecta el callback de recepción con la UI y activa el modo emulación si el socket no puede enlazarse.

### `src/network/broadcast.py`

Contiene la clase `MeshNetwork`.

Funciones principales:

- Configura un socket UDP con `AF_INET`, `SOCK_DGRAM` y `SO_BROADCAST`.
- Usa el puerto `5005` y la IP de difusión `255.255.255.255`.
- Inicia un hilo daemon para escuchar mensajes sin bloquear la interfaz.
- Envía mensajes codificados en UTF-8 mediante `send_message(payload)`.
- Entrega los mensajes recibidos a la UI mediante un callback.

### `src/ui/gui.py`

Contiene la interfaz gráfica `EmergencyGUI`.

Elementos visuales:

- Título principal: `Red Post-Desastre`.
- Historial de mensajes con desplazamiento.
- Campo de entrada para escribir alertas.
- Botón principal `Enviar Alerta`.
- Panel de botones informativos y funcionales.

## Botones de la interfaz

### `Enviar Alerta`

Toma el texto escrito en la entrada, lo limita a 140 caracteres recomendados, lo agrega al historial de forma local y lo envía por la red si está disponible.

### `¿Qué hace esta red?`

Muestra en el historial una explicación rápida de cada botón principal de la aplicación.

### `Mostrar estado`

Indica si la aplicación está usando la red real o el modo emulación, y muestra la IP local detectada.

### `Modo Emulación`

Activa manualmente la simulación visual. Sirve para demostrar el comportamiento de la app cuando la red física no está disponible.

### `Limpiar historial`

Borra el historial visible del chat sin eliminar el campo de entrada. La entrada sigue disponible para escribir nuevas alertas.

## Modo emulación

Si falla el `bind()` del puerto UDP por permisos, firewall o problemas de adaptador, la aplicación entra en modo emulación.

En ese modo:

- Los mensajes escritos por el usuario aparecen en su propia pantalla como confirmación local.
- Se inyecta automáticamente un mensaje simulado cada 15 segundos desde la IP ficticia `10.0.0.99`.
- La aplicación permanece abierta y funcional para fines de demostración.

## Cómo ejecutar

Desde la carpeta raíz del proyecto:

```bash
python src/main.py
```

## Notas de diseño

- La interfaz conserva un estilo oscuro, simple y legible.
- La entrada de texto no fue eliminada.
- Los botones se integran en un panel separado para no romper el diseño original.
- Todo el código está comentado en español.

## Requisitos

- Python 3
- No se requieren dependencias externas
