# Revisión técnica previa al diseño visual

**16 de diciembre de 2026 · Rama desarrollo · 86984c0**  
Corrección sobre el documento inicial. Los requisitos de esta matriz reflejan las decisiones actuales. Cada resultado se refiere al escenario comprobado. La aceptación visual se registra por separado.

| ID | Comportamiento | Caso y componente | Evidencia | Resultado |
|---|---|---|---|---|
| RF01 | Alta con nombre, correo y contraseña | CU01 · Autenticacion | test_registro, test_rf01_datos_invalidos, test_rf01_clave_comun_no_crea_cuenta | Pasa |
| RF02 | Cuenta activa y bloqueo de cinco minutos tras cinco fallos | CU02 · Autenticacion | test_rf02_bloqueo_reapertura, test_rf02_reinicio_fallos | Pasa |
| RF03 | Cerrar sesión y retirar datos visibles | CU02 · Autenticacion y vistas | test_permisos | Servicio probado. Falta volver atrás desde la interfaz |
| RF04 | Restringir operaciones por perfil | CU02 · Usuario | test_rf04_admin_no_reserva, test_permisos | Pasa |
| RF05 | Registrar destinos de Chile con precio en pesos | CU03 · Destino | test_rf05_tope_y_duplicado | Pasa |
| RF06 | Actualizar la tarifa sin alterar reservas previas | CU03 · Destinos | test_tarifa | Pasa |
| RF07 | Borrar si no hay itinerarios y desactivar en caso contrario | CU03 · Destinos | test_rf07_retirar_destinos | Pasa |
| RF08 | Listar destinos y ocultar salidas con bajas | CU04 · Destinos y oferta | test_agencia, test_rf07_retirar_destinos | Pasa |
| RF09 | Validar fechas y destinos distintos | CU05 · Paquete | test_rf09_fechas_y_tramos | Pasa |
| RF10 | Calcular la tarifa por persona y pedir nueva confirmación si cambia | CU05 y CU06 · Paquete | test_tarifa, test_rf15_cambio_de_precio_informa_total | Pasa |
| RF11 | Publicar únicamente salidas futuras válidas | CU05 · Paquetes | test_fecha, test_catalogo | Pasa |
| RF12 | Modificar la capacidad sin bajar de las plazas vendidas | CU05 · Paquete y SQL | test_capacidad, test_rf12_capacidad_sql | Pasa |
| RF13 | Eliminar sin ventas y archivar con historial | CU05 · Paquetes | test_rf13_borrar_paquete_sin_ventas, test_rf13_archivar_incluso_con_cancelaciones | Pasa |
| RF14 | Consultar precio y plazas, filtrar por viaje o destino | CU06 · Paquetes | test_catalogo, test_01_elqui | Pasa |
| RF15 | Confirmar la cantidad completa o rechazar | CU07 · Reservas | test_concurrencia, test_01_elqui, test_rf15_reversion | Pasa |
| RF16 | Recuperar solo el historial del titular | CU08 · ReservaRepositorio | test_tarifa y test_01_elqui, que confirma que Luis no ve la reserva de Ana | Pasa |
| RF17 | Cancelar una sola vez antes de salir | CU09 · Cliente | test_doble, test_mismo_dia, test_rf17_autor_de_cancelacion | Pasa |
| RF18 | Resumir plazas e importe confirmado | CU10 · Reservas | test_agencia, test_rf04_admin_no_reserva | Pasa en servicio. Falta revisión visual |
| RF19 | Cancelar como agencia hasta el día de salida con motivo y responsable | CU11 · Administrador | test_cp34b_agencia_y_cliente_en_salida, test_cp35_agencia_fuera_de_plazo | Pasa |
| RNF01 | PBKDF2 con sal individual | Autenticacion | test_registro | Pasa en los escenarios comprobados |
| RNF02 | Verificar la sesión y el rol en el servicio | Autenticacion | test_rnf02_cuenta_desactivada | Pasa |
| RNF03 | Mantener atomicidad e integridad referencial | Repositorio | test_rf15_reversion, test_concurrencia | Pasa |
| RNF04 | Conservar datos al reabrir y migrar | db y almacenamiento | test_migrar_v2_con_historial, test_demo_separada_y_respaldo | Pasa |
| RNF05 | Al menos 19 de 20 consultas bajo 2 s con 1.000 paquetes | Paquetes.catalogo | 20 consultas sobre SQLite temporal con dos tramos por paquete | 20 de 20, de 243,92 a 300,94 ms. No mide dibujado de pantalla |
| RNF06 | Mensajes en español y formularios utilizables | Interfaz | Galería previa y ensayo manual pendiente | Pendiente |
| RNF07 | Probar sin interfaz y alinear UML y código | Dominio y servicios | 54 pruebas automatizadas y modelo editable | Falta cotejo final del UML |
| RNF08 | Separar y proteger datos personales | almacenamiento | test_no_reiniciar_base_invalida, test_instalacion_unica | Falta verificar permisos efectivos en la cuenta de Windows de destino |

## Repetición

```powershell
python -B -m unittest -v test_sistema practica test_benjamin test_integracion test_almacenamiento
```

Se probaron 54 métodos. Para la entrega hay que repetirlos después de los cambios visuales. Las pruebas de preparación de archivos emplearon un directorio temporal. No se abrió una base real del usuario.
