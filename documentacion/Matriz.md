# Matriz de trazabilidad · Viajes Aventura

**17 de diciembre de 2026 · Código 708e3f3 · Windows y Python 3.11**

El [catálogo de requisitos](Requerimientos.md) desarrolla la prioridad, el actor y la aceptación. CU remite a la lámina 01. Las clases y tablas se identifican en 02 y 03. R1 y R2 son los procesos de la lámina 04. A1 y A2 son los de la 05. Acceso y autorización son condiciones comunes de los procesos privados. [Abrir los modelos](Modelo.md).

La evidencia indica qué prueba se ejecutó. Un resultado favorable se limita a los casos ensayados. La inspección de widgets ocultos no acredita el aspecto de la aplicación en el equipo de destino.

| ID | Comportamiento | Caso y proceso | Clase o persistencia | Evidencia | Resultado |
|---|---|---|---|---|---|
| RF01 | Alta con nombre, correo y contraseña | CU01 | Autenticacion · usuario | test_registro, test_rf01_datos_invalidos, test_correo_dominio, test_rf01_clave_comun_no_crea_cuenta | Pasa en los casos ensayados. |
| RF02 | Cuenta activa y bloqueo de cinco minutos tras cinco fallos | CU02 | Autenticacion · usuario | test_rf02_bloqueo_reapertura, test_rf02_reinicio_fallos | Pasa en los casos ensayados. |
| RF03 | Cerrar sesión y retirar datos visibles | CU02 | Autenticacion · usuario | test_sistema.Sistema.test_permisos | Rechazo sin sesión probado. Resta navegación manual en destino. |
| RF04 | Restringir operaciones por perfil | CU02 | Usuario · Autenticacion | test_rf04_admin_no_reserva, test_sistema.Sistema.test_permisos | Pasa en los casos ensayados. |
| RF05 | Registrar destinos de Chile con precio en pesos | CU03 · A1 | Destino · destinos.py | test_rf05_tope_y_duplicado | Pasa en los casos ensayados. |
| RF06 | Actualizar la tarifa sin alterar reservas previas | CU03 · A1 | Destino · destinos.py | test_tarifa, test_destino_reemplazado | Pasa en los casos ensayados. |
| RF07 | Borrar si no hay itinerarios y desactivar en caso contrario | CU03 · A2 | Destino · destinos.py | test_rf07_retirar_destinos | Pasa en los casos ensayados. |
| RF08 | Listar destinos y ocultar salidas con bajas | CU04 · A1 | Destino · destinos.py | test_agencia, test_rf07_retirar_destinos | Pasa en los casos ensayados. |
| RF09 | Validar fechas y destinos distintos | CU05 · A1 | Paquete · paquete_destino | test_rf09_fechas_y_tramos | Pasa en los casos ensayados. |
| RF10 | Calcular la tarifa por persona y pedir nueva confirmación si cambia | CU05–07 y CU13 · A1/R1 | Paquete.precio · detalle | test_tarifa, test_oferta_modificada, test_rf15_cambio_de_precio_informa_total | Pasa en los casos ensayados. |
| RF11 | Publicar únicamente salidas futuras válidas | CU05 · A1 | Paquetes · oferta | test_fecha, test_catalogo | Pasa en los casos ensayados. |
| RF12 | Proteger las condiciones y ajustar cupos | CU05 · A1 | PaqueteRepositorio · paquete | test_rechaza_editar_reemplazo, test_preserva_capacidad_ajena, test_revision_ruta_y_tarifa, test_capacidad, test_rf12_capacidad_sql, test_rf12_historial_y_edicion_concurrente, test_rf12_edicion_obsoleta, test_itinerario_editable_y_bloqueado | Historial protegido y cupo editable verificados. |
| RF13 | Eliminar sin ventas y archivar con historial | CU05 · A2 | Paquetes · reserva | test_rechaza_retirar_reemplazo, test_rf13_borrar_paquete_sin_ventas, test_rf13_archivar_incluso_con_cancelaciones | Pasa en los casos ensayados. |
| RF14 | Consultar precio y plazas, filtrar por viaje o destino | CU06 · R1 | Paquetes.catalogo · oferta | test_catalogo, test_01_elqui | Pasa en los casos ensayados. |
| RF15 | Confirmar la cantidad completa o rechazar | CU07 · R1 | Reservas · reserva y detalle | test_concurrencia, test_01_elqui, test_rf15_reversion, test_oferta_modificada, test_confirmacion_desactualizada | Pasa en los casos ensayados. |
| RF16 | Recuperar solo el historial del titular | CU08 · consulta independiente | ReservaRepositorio · historial | test_tarifa, test_01_elqui, test_proxima_y_desglose, test_historial_y_plazo | Se verificó el desglose y la selección del siguiente viaje. |
| RF17 | Cancelar una sola vez antes de salir | CU09 · R2 | Cliente · Reserva.cancelar | test_doble, test_mismo_dia, test_rf17_autor_de_cancelacion | Pasa en los casos ensayados. |
| RF18 | Resumir confirmadas y buscar por viaje o destino | CU10 · consulta independiente | Reservas.resumen · ui.py | test_agencia, test_rf04_admin_no_reserva, test_filtro_global | Filtré por Vicuña sin cambiar el total global. Verifiqué el filtro con Tk oculto con ayuda de Codex. |
| RF19 | Cancelar como agencia hasta el día de salida con motivo y responsable | CU11 · R2 | Administrador · Reserva.cancelar | test_cp34b_agencia_y_cliente_en_salida, test_cp35_agencia_fuera_de_plazo, test_cp36_sin_motivo, test_agencia | Pasa en los casos ensayados. |
| RF20 | Buscar o registrar ficha | CU12 | UsuarioRepositorio · ficha | test_venta_sin_cuenta, test_agente_ficha_y_venta, test_ficha_inactiva_y_precio | Ficha sin contraseña y búsqueda exacta. |
| RF21 | Venta asistida | CU13 · R1 | Reservas.vender · reserva | test_titular_y_autor, test_agente_cuenta_existente, test_dos_agentes | Cupos compartidos y titular conservado. |
| RF22 | Ventas propias y permisos | CU14 | AgenteVentas · mis_ventas | test_dos_agentes, test_ventas.Ventas.test_permisos, test_agregar_agente_a_demo_anterior | Acceso limitado al agente activo. |
| RNF01 | PBKDF2 con sal individual | CU01–02 | Autenticacion · usuario | test_registro, test_limites_longitud, test_contrasena_comun | Pasa en los casos ensayados. |
| RNF02 | Verificar la sesión y el rol en el servicio | CU02–11 | Usuario · Autenticacion | test_rnf02_cuenta_desactivada | Pasa en los casos ensayados. |
| RNF03 | Mantener atomicidad e integridad referencial | A1/A2 y R1/R2 | Repositorio.escritura · db.py | test_rf15_reversion, test_concurrencia | Pasa en los casos ensayados. |
| RNF04 | Conservar datos al reabrir y migrar | A1/A2 y R1/R2 | db.py · almacenamiento.py | test_migrar_v2_con_historial, test_migracion_v3, test_migrar_v4, test_demo_separada_y_respaldo | Pasa en los casos ensayados. |
| RNF05 | Al menos 19 de 20 consultas bajo 2 s con 1.000 paquetes | CU06 | Paquetes.catalogo | medir_catalogo.py | 20/20 bajo 2 s. De 188,88 a 206,93 ms. |
| RNF06 | Mensajes en español y formularios utilizables | CU01–14 | Aplicacion · ui.py · vista_agente.py | test_agente_cuenta_existente, test_agente_ficha_y_venta, test_total_y_cupos, test_proxima_y_desglose, test_itinerario_editable_y_bloqueado | Recorridos de widgets aprobados. Falta comprobar escala y legibilidad en destino. |
| RNF07 | Probar sin interfaz y alinear UML y código | Todos | modelos.py · servicios.py | 65 pruebas fuera de la interfaz y cotejo con 02 y 03 | Se cotejaron los seis tipos del dominio y las tablas. |
| RNF08 | Separar y proteger datos personales | CU01–14 | permisos.py · almacenamiento.py · vista_agente.py | test_respaldo_con_lector_adicional, test_permisos_antes_de_escribir_o_abrir, test_archivo_exclusivo | ACL temporal verificada en Windows. Pendiente otra cuenta real y otro equipo. |

## Resultados reproducibles

Ejecutar los comandos del [README](../README.md) desde la raíz del proyecto. En el ensayo de Windows con Tkinter se completaron 88 pruebas, incluidas ocho de widgets con ventanas ocultas. Se corrigió el cierre de Tk cancelando las tareas pendientes de cada raíz de prueba. La verificación del permiso de un lector adicional se limita a Windows.

- [Registro de unittest](evidencias/pruebas.txt)
- [Veinte mediciones del servicio de catálogo](evidencias/rendimiento.txt)
- [Alcance de la protección local](Seguridad.md)
