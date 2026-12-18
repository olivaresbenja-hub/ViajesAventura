# Viajes Aventura

Desarrollé esta aplicación de escritorio para TI3021 con apoyo de Codex y Claude. Permite mantener destinos y paquetes, reservar plazas y consultar el historial. Usa Python 3.11 y SQLite. Se puede ejecutar con Tkinter y ttk o con CustomTkinter. La versión académica se inicia con datos ficticios.

## Arranque en un equipo sin demo

Desde esta carpeta ejecuta los comandos por separado. Guarda las credenciales temporales que aparecen en la primera ejecución.

```powershell
python demo.py
python main.py
```

Si la demostración ya existe, ejecuta solamente `python main.py`. El [manual de inicio](INICIO.md) explica las cuentas, los permisos locales y los efectos del reinicio.

## Documentación

- [Necesidades, prioridades y 30 requisitos](documentacion/Requerimientos.md)
- [Matriz de trazabilidad y pruebas](documentacion/Matriz.md)
- [Gestión ágil, Product Backlog y Sprint Backlog](documentacion/Gestion_agil.md)
- [Diagramas de casos de uso, clases, datos y procesos](documentacion/Modelo.md)
- [Protección de datos y límites de la demo](documentacion/Seguridad.md)

## Comprobación

```powershell
python -B -m unittest -v test_revision test_ventas test_sistema practica test_benjamin test_integracion test_almacenamiento test_cuaderno prueba_interfaz
python -B medir_catalogo.py
```

Las pruebas generan datos temporales. La medición cubre la consulta del servicio y excluye el dibujo de la pantalla. El esquema inicial se actualiza a v5 desde db.py. No se necesita un servidor externo.

## Venta asistida

Con demo.py preparo dos cuentas de cliente, una de agente y una de administrador con contraseñas aleatorias. Desde el registro público solo puedo crear clientes. Dejé fuera la gestión de personal. Para una demo anterior sin agente cierro la aplicación y ejecuto una sola vez `python demo.py --agregar-agente`. Conservo las reservas y las cuentas existentes. La migración de SQLite a v5 guarda una copia de la base anterior si hay usuarios. No uso versiones anteriores a v5 para abrir la base actualizada.

1. Entro con agente@viajes.invalid y la clave que imprimió la terminal.
2. Busco ana@viajes.invalid, elijo «Usar esta ficha» y confirmo tres plazas de Valle del Elqui. En una demo limpia obtengo $150.000.
3. En Mis ventas veo la operación. Al entrar como Ana veo la misma reserva en Mis reservas. En el detalle administrativo compruebo quién la registró.
4. Para un cliente sin cuenta uso Clientes y Nueva ficha. Registro un nombre y un correo ficticios. La ficha no crea acceso ni permite registrarse después con ese mismo correo sin un proceso de verificación, que queda fuera de esta versión.
