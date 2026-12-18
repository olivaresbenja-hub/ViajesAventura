# Viajes Aventura · Modelos de la versión 708e3f3

## Índice de modelos

[Leer las cinco láminas en PDF](Modelos.pdf) · Fuentes BPMN 2.0 para editar [reservas](diagramas/04-BPMN-reservas.bpmn) y [catálogo](diagramas/05-BPMN-catalogo.bpmn). Los diagramas de procesos son descriptivos y no se ejecutan como flujos automatizados.

| Lámina vectorial | Lectura | Referencia técnica |
|---|---|---|
| [01 · Casos de uso](diagramas/01-Casos-de-uso.svg) | Visitante, cliente, agente y administrador. CU01 a CU14. | ui.py y servicios.py |
| [02 · Clases](diagramas/02-Clases.svg) | Las siete clases del dominio y sus operaciones. | modelos.py y reglas_benjamin.py |
| [03 · Entidad y relación](diagramas/03-Entidad-relacion.svg) | Datos, autoría y conservación de precios. | esquema.sql, v3.sql, v4.sql y v5.sql |
| [04 · Reserva y cancelación](diagramas/04-BPMN-reservas.svg) | R1 confirma una venta. R2 evalúa una cancelación posterior. | aplicacion/reservas.py |
| [05 · Administración del catálogo](diagramas/05-BPMN-catalogo.svg) | A1 crea o edita. A2 resuelve las bajas según referencias. | aplicacion/destinos.py y aplicacion/paquetes.py |

Las láminas SVG se pueden abrir en un navegador o editar como vectores. Los dos bloques Mermaid siguientes permiten modificar también el UML de dominio y el modelo de datos como texto. Los BPMN muestran procesos de negocio a nivel de decisión. El acceso válido es precondición de los procesos privados. Cada inicio y fin corresponde a su propio proceso. Las consultas de catálogo e historial también se realizan de forma independiente.

### Responsabilidades en el código

Aplicacion recoge la selección. Servicios expone las operaciones de Autenticacion, Destinos, Paquetes y Reservas. Las clases de dominio validan reglas sin tener que consultar SQLite. Repositorio agrupa UsuarioRepositorio, DestinoRepositorio, PaqueteRepositorio y ReservaRepositorio. escritura abre una transacción de escritura inmediata para volver a comprobar los datos antes de confirmar.

Usuario define las operaciones abstractas permite y puede_cancelar. Cliente exige titularidad y una fecha anterior a la salida. Administrador exige motivo y admite el día de salida. Reserva.cancelar consulta el perfil mediante polimorfismo y devuelve los datos de la transición. La sesión mantiene el identificador interno y vuelve a consultar el rol activo. La propiedad precio se deriva de la ruta y la tarifa histórica queda en detalle.

La clase Reserva toma solo la información necesaria para evaluar una cancelación. El historial completo se obtiene mediante una consulta del repositorio. Las asociaciones del diagrama no implican que todos los registros SQL se carguen como atributos de Python.

## Clases de dominio

```mermaid
classDiagram
    class Usuario {
        <<abstract>>
        +int id
        +permite(accion) bool
        +puede_cancelar(reserva, hoy, motivo) bool
    }
    class Cliente {
        +str estado_cancelacion
        +permite(accion) bool
        +puede_cancelar(reserva, hoy, motivo) bool
    }
    class Administrador {
        +str estado_cancelacion
        +permite(accion) bool
        +puede_cancelar(reserva, hoy, motivo) bool
    }
    class Reserva {
        +int id
        +Optional~int~ cliente_id
        +date inicio
        +str estado
        +cancelar(usuario, hoy, motivo) tuple
    }
    class Paquete {
        +str nombre
        +date inicio
        +date fin
        +int capacidad
        +tuple ruta
        +int vendidas
        +int precio
        +validar_salida(hoy)
        +reservar(plazas, precio_visto, hoy) int
    }
    class Destino {
        +str nombre
        +int costo_clp
        +bool activo
        +desde_fila(fila) Destino
    }
    Usuario <|-- Administrador
    class AgenteVentas {
        +permite(accion) bool
        +puede_cancelar(reserva, hoy, motivo)
    }
    Usuario <|-- AgenteVentas
    Usuario <|-- Cliente
    Cliente "0..1" -- "0..*" Reserva : titular
    Reserva ..> Usuario : consulta permiso
    Paquete "1" -- "0..*" Reserva : salida contratada
    Paquete "0..*" o-- "2..100" Destino : ruta ordenada
```

La multiplicidad de destinos corresponde a un paquete listo para vender. El borrador SQL puede estar vacío durante una transacción. El enlace entre Reserva y Paquete se resuelve mediante el repositorio. Los objetos son inmutables. Reserva.cancelar devuelve el estado y el motivo que el servicio guarda con la identidad de la sesión. El cambio se confirma en SQLite al terminar la transacción.

## Entidad y relación · SQLite v5

```mermaid
erDiagram
    usuario ||--o{ reserva : registra
    usuario o|--o| ficha : acceso
    ficha ||--o{ reserva : titular
    ficha {
        INTEGER id PK
        INTEGER usuario_id FK,UK
        TEXT nombre
        TEXT correo UK
    }
    usuario o|--o{ reserva : cancela
    paquete ||--o{ reserva : recibe
    paquete ||--o{ paquete_destino : ordena
    destino ||--o{ paquete_destino : integra
    reserva ||--|{ detalle : conserva
    usuario {
        INTEGER id PK
        TEXT correo UK
        TEXT nombre
        BLOB sal
        BLOB clave_hash
        INTEGER fallos
        INTEGER bloqueo
        TEXT rol
        INTEGER activo
    }
    destino {
        INTEGER id PK
        TEXT nombre
        TEXT pais
        TEXT descripcion
        INTEGER costo_clp
        INTEGER activo
    }
    paquete {
        INTEGER id PK
        TEXT nombre
        TEXT inicio
        TEXT fin
        INTEGER capacidad
        BLOB revision
        TEXT estado
    }
    paquete_destino {
        INTEGER paquete_id PK,FK
        INTEGER destino_id PK,FK
        INTEGER orden
    }
    reserva {
        INTEGER id PK
        INTEGER cliente_id FK
        INTEGER creada_por FK
        INTEGER paquete_id FK
        INTEGER plazas
        INTEGER precio_unitario_clp
        INTEGER total_clp
        TEXT creada_utc
        TEXT estado
        TEXT motivo
        TEXT cancelada_utc
        INTEGER devolucion_clp
        INTEGER cancelada_por FK
    }
    detalle {
        INTEGER reserva_id PK,FK
        INTEGER orden PK
        TEXT destino
        INTEGER tarifa
    }
```

El titular siempre existe. El autor de la cancelación queda vacío en las reservas confirmadas y en cancelaciones anteriores cuyo responsable se desconoce. La pareja nombre y país es única en destino. Dentro de cada paquete la posición de un tramo es única. La vista oferta suma las tarifas vigentes de los tramos y descuenta únicamente plazas confirmadas. El detalle preserva el nombre y el valor de cada tramo al contratar.

## Flujos alternativos que tuve en cuenta

- CU02. Para entrar valido las credenciales y el bloqueo. Para salir necesito una sesión activa y retiro las vistas privadas.
- CU03 y A1. Puedo crear un destino o abrir uno para editarlo. Si otra sesión cambió sus datos, debo volver al listado. En A2 lo desactivo si está en uso y lo elimino si no tiene referencias.
- CU05. Si existen reservas incluso canceladas, mantengo nombre, fechas y recorrido. Solo ajusto la capacidad respetando las plazas vendidas. Para otra ruta creo otro paquete.
- CU07 y R1. Si al confirmar cambian la fecha, el nombre, el recorrido o una tarifa, vuelvo al catálogo sin registrar la venta. Para reservar necesito confirmar la nueva oferta.
- CU08 y CU10. Consulto historial y resumen sin iniciar R2. Este proceso empieza solo si solicito una cancelación.

En CU12 busco al titular por correo exacto. En CU13 comparo los datos y la oferta dentro de la transacción. CU14 consulta por creada_por. La columna reserva.cliente_id apunta a ficha.id. Para cancelar como cliente, el repositorio resuelve el usuario vinculado a esa ficha.

En el dominio uso Reserva.cliente_id para representar la cuenta vinculada. Si el agente vende a alguien sin cuenta, ese valor es None. En la tabla reserva siempre guardo el identificador de la ficha.

En A1 y A2 comparo la revisión del paquete dentro de la transacción de escritura. SQLite genera 16 bytes aleatorios al crear el paquete y al modificar sus condiciones. Al editar el recorrido paso por borrador y vuelvo a publicar. Una tarifa nueva también cambia la revisión de los paquetes afectados. Ante una diferencia detengo la operación y vuelvo a cargar el listado antes de reintentar.
