# Viajes Aventura · Modelo de la versión 86984c0

Los dos diagramas recogen el dominio y la persistencia antes de la revisión visual. Los campos de una clase representan la información que necesita para decidir, mientras que las tablas conservan también información histórica y técnica.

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
        +int cliente_id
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
    Usuario <|-- Cliente
    Cliente "1" -- "0..*" Reserva : titular
    Reserva ..> Usuario : consulta permiso
    Paquete "1" -- "0..*" Reserva : salida contratada
    Paquete "0..*" o-- "2..100" Destino : ruta ordenada
```

La multiplicidad de destinos corresponde a un paquete listo para vender. El borrador SQL puede estar vacío durante una transacción. El enlace entre Reserva y Paquete se resuelve mediante el repositorio. Los objetos son inmutables. Reserva.cancelar devuelve el estado y el motivo que el servicio guarda con la identidad de la sesión. El cambio se confirma en SQLite al terminar la transacción.

## Entidad y relación · SQLite v3

```mermaid
erDiagram
    usuario ||--o{ reserva : contrata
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
