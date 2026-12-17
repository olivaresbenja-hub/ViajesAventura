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

- [Necesidades, prioridades y 27 requisitos](documentacion/Requerimientos.md)
- [Matriz de trazabilidad y pruebas](documentacion/Matriz.md)
- [Gestión ágil, Product Backlog y Sprint Backlog](documentacion/Gestion_agil.md)
- [Diagramas de casos de uso, clases, datos y procesos](documentacion/Modelo.md)
- [Protección de datos y límites de la demo](documentacion/Seguridad.md)

## Comprobación

```powershell
python -B -m unittest -v test_sistema practica test_benjamin test_integracion test_almacenamiento test_cuaderno prueba_interfaz
python -B medir_catalogo.py
```

Las pruebas generan datos temporales. La medición cubre la consulta del servicio y excluye el dibujo de la pantalla. El esquema inicial se actualiza a v3 desde db.py. No se necesita un servidor externo.
