# Viajes Aventura · Cuaderno de viaje

Abre una terminal en esta carpeta con Python 3.11 y Tkinter. Para usar la ventana de CustomTkinter ejecuta `python -m pip install -r requirements.txt`. Si falta esa biblioteca, la aplicación usa Tkinter y ttk.

1. En un equipo sin demo, ejecuta `python demo.py` una vez. Guarda los correos y claves temporales que aparecen en la terminal. Si ya tienes la demo, usa las claves anteriores.
2. Ejecuta `python main.py`. Entra como Ana para explorar los viajes o como Admin para revisar las reservas.
3. Para reproducir las capturas, reserva con Ana tres plazas al Valle del Elqui y una al Lago Llanquihue en una demo nueva. Sal y entra con la cuenta de administrador. El resumen debe mostrar cuatro plazas y $220.000.
4. El selector de la cabecera alterna entre Auto, Día y Noche. Auto sigue la hora del equipo y usa la versión clara desde las 07:00 hasta antes de las 19:00. Al reiniciar vuelve a Auto.

La demo guarda sus datos fuera del proyecto. Si perdiste las claves, `python demo.py --reiniciar` reemplaza la base de demostración y genera otras claves. Se pierden las reservas y cuentas de esa demo. Cierra la aplicación antes de reiniciarla.

Para ejecutar las pruebas usa `python -B -m unittest test_sistema practica test_benjamin test_integracion test_almacenamiento test_cuaderno`.

El calendario de administración muestra 14 días por vez. Las flechas cambian el intervalo de ocupación. Las cifras superiores corresponden a todas las reservas confirmadas. El buscador filtra solo la tabla. La ilustración depende del nombre exacto del paquete. Los viajes nuevos aparecen sin paisaje.
