# Viajes Aventura · Cuaderno de viaje

Abre una terminal en esta carpeta con Python 3.11 y Tkinter. Para usar la ventana de CustomTkinter ejecuta `python -m pip install -r requirements.txt`. Si falta esa biblioteca, la aplicación usa Tkinter y ttk.

1. En un equipo sin demo, ejecuta `python demo.py` una vez. Guarda los correos y claves temporales que aparecen en la terminal. Si ya tienes la demo, usa las claves anteriores.
2. Ejecuta `python main.py`. Entra como Ana para explorar los viajes o como Admin para revisar las reservas.
3. Para reproducir las capturas, reserva con Ana tres plazas al Valle del Elqui y una al Lago Llanquihue en una demo nueva. Sal y entra con la cuenta de administrador. El resumen debe mostrar cuatro plazas y $220.000.
4. El selector de la cabecera alterna entre Auto, Día y Noche. Auto sigue la hora del equipo y usa la versión clara desde las 07:00 hasta antes de las 19:00. Al reiniciar vuelve a Auto.

La demo guarda sus datos fuera del proyecto. Si perdiste las claves, `python demo.py --reiniciar` reemplaza la base de demostración y genera otras claves. Se pierden las reservas y cuentas de esa demo. Cierra la aplicación antes de reiniciarla.

Para ejecutar las pruebas sin ventanas usa `python -B -m unittest test_revision test_ventas test_sistema practica test_benjamin test_integracion test_almacenamiento test_cuaderno`. Para incluir los ocho recorridos de widgets añade `prueba_interfaz` al comando. Requieren Tk y un escritorio disponible. Las ventanas se mantienen ocultas durante las pruebas.

En Windows se utiliza Windows PowerShell sin perfiles para crear y comprobar la carpeta privada de datos. Una regla de acceso de otra cuenta puede impedir el arranque. Conserva los archivos y revisa la configuración del equipo si aparece esa advertencia. No se requieren permisos de administrador para la instalación de demostración. Consulta [Seguridad](documentacion/Seguridad.md).

Los paquetes con historial conservan sus fechas, nombre e itinerario. Para ajustar el cupo, indica como mínimo las plazas vendidas. Para cambiar las condiciones, crea otro paquete.

El calendario de administración muestra 14 días por vez. Las flechas cambian el intervalo de ocupación. Las cifras superiores corresponden a todas las reservas confirmadas. El buscador filtra solo la tabla. La ilustración depende del nombre exacto del paquete. Los viajes nuevos aparecen sin paisaje.

## Venta asistida

Con demo.py preparo dos cuentas de cliente, una de agente y una de administrador con contraseñas aleatorias. Desde el registro público solo puedo crear clientes. Dejé fuera la gestión de personal. Para una demo anterior sin agente cierro la aplicación y ejecuto una sola vez `python demo.py --agregar-agente`. Conservo las reservas y las cuentas existentes. La migración de SQLite a v5 guarda una copia de la base anterior si hay usuarios. No uso versiones anteriores a v5 para abrir la base actualizada.

1. Entro con agente@viajes.invalid y la clave que imprimió la terminal.
2. Busco ana@viajes.invalid, elijo «Usar esta ficha» y confirmo tres plazas de Valle del Elqui. En una demo limpia obtengo $150.000.
3. En Mis ventas veo la operación. Al entrar como Ana veo la misma reserva en Mis reservas. En el detalle administrativo compruebo quién la registró.
4. Para un cliente sin cuenta uso Clientes y Nueva ficha. Registro un nombre y un correo ficticios. La ficha no crea acceso ni permite registrarse después con ese mismo correo sin un proceso de verificación, que queda fuera de esta versión.
