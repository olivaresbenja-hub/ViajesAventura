# Guía de la demostración

Para iniciar la aplicación sigue los [pasos del README](README.md). Si quieres utilizar CustomTkinter, ejecuta `python -m pip install -r requirements.txt`. Sin esa biblioteca, la aplicación usa Tkinter y ttk.

## Venta asistida en una demo nueva

La primera ejecución de `demo.py` crea dos clientes, un agente y un administrador con claves aleatorias. El registro público solo permite crear clientes.

1. Entra con `agente@viajes.invalid` y la clave que apareció en la terminal.
2. Busca `ana@viajes.invalid`, elige «Usar esta ficha» y confirma tres plazas de Valle del Elqui. El total es $150.000.
3. Comprueba la operación en «Mis ventas». Cierra sesión y entra con la cuenta de Ana para verla en «Mis reservas».
4. Entra con la cuenta de administrador. El resumen muestra tres plazas reservadas de cinco y el detalle identifica al agente.

En «Clientes» puedes crear una ficha para alguien sin cuenta. La ficha no permite iniciar sesión. El registro público tampoco vincula una cuenta nueva a un correo que ya tenga ficha.

## Catálogo y administración

El tema automático usa la hora local. Muestra el modo claro desde las 07:00 hasta antes de las 19:00. También puedes elegir Día o Noche manualmente.

El calendario administrativo muestra 14 días. El buscador filtra la tabla y el resumen mantiene los totales de todas las reservas confirmadas. Si un paquete tiene historial, conserva el nombre, las fechas y la ruta. Puedes ajustar su capacidad respetando las plazas vendidas.

## Datos y recuperación de acceso

- **Demo anterior sin agente.** Cierra la aplicación y ejecuta `python demo.py --agregar-agente` una vez. Las cuentas y reservas existentes se conservan.
- **Actualización de SQLite.** Al migrar a la versión 5 se guarda una copia de la base anterior si tiene usuarios. Evita abrir la base actualizada con versiones anteriores del programa.
- **Claves perdidas.** Cierra la aplicación. El comando `python demo.py --reiniciar` reemplaza la base de demostración y genera claves nuevas. **Se pierden las reservas y cuentas de esa demo.**

Los datos se guardan fuera del proyecto. En Windows la aplicación usa Windows PowerShell para verificar los permisos de la carpeta privada. Si aparece una advertencia de acceso, conserva los archivos y revisa la [guía de seguridad](documentacion/Seguridad.md).
