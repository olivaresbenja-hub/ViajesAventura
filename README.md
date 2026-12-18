# Viajes Aventura

## Entrega · TI3021

- [Informe técnico en PDF · 23 páginas](entrega/Informe_Viajes_Aventura.pdf)
- [Informe editable en Word](entrega/Informe_Viajes_Aventura.docx)
- [Bitácora de decisiones con IA](entrega/Bitacora.md)
- [Descargar la entrega completa en ZIP](https://raw.githubusercontent.com/olivaresbenja-hub/ViajesAventura/main/entrega/Viajes_Aventura.zip)

El ZIP incluye el código, la documentación, las pruebas, el informe y la bitácora. Para ejecutar la aplicación desde el ZIP, abre la carpeta `ViajesAventura`.

## Aplicación

Aplicación de escritorio para TI3021. El cliente puede reservar un viaje o pedir que un agente lo haga a su nombre. Ambos consultan los mismos precios y cupos. El administrador gestiona destinos, paquetes y cancelaciones.

Usé Python 3.11, SQLite y Tkinter. Conté con el apoyo de Codex y Claude durante el desarrollo.

## Primera ejecución

La demostración utiliza datos ficticios. Ejecuta el primer comando una sola vez y guarda las claves que aparecen en la terminal. El segundo abre la aplicación.

```powershell
python demo.py
python main.py
```

En el [manual de inicio](INICIO.md) explico cómo probar la venta asistida y recuperar el acceso a la demo.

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

Las 88 pruebas usan datos temporales. Las ocho de interfaz requieren un escritorio disponible. Para ejecutar las otras 80, omite `prueba_interfaz`. La [medición del catálogo](documentacion/evidencias/rendimiento.txt) excluye el dibujo de la ventana.
