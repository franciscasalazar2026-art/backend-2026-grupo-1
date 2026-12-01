# Documentación técnica del sistema de gestión de citas

## 1. Introducción

El proyecto consiste en una API REST desarrollada con FastAPI para gestionar clientes, profesionales, servicios y citas. El sistema utiliza PostgreSQL como motor de base de datos, SQLAlchemy para la interacción con los datos y Alembic para administrar las migraciones.

La aplicación incorpora autenticación mediante JWT, control de acceso por roles y recuperación de contraseñas. Su estructura organiza las responsabilidades en distintas capas para facilitar el mantenimiento y la separación de componentes.

## 2. Arquitectura del sistema

El proyecto utiliza una arquitectura por capas que incorpora el uso de puertos y adaptadores para separar la lógica de aplicación de los detalles de persistencia.

### 2.1. Capa de presentación

Se encuentra en `app/presentation/` y se encarga de recibir las solicitudes HTTP, validar los datos de entrada y entregar las respuestas.

Sus principales componentes son:

- `routers/`: contiene los endpoints de autenticación, clientes, citas, profesionales y servicios.
- `schemas/dtos/`: define los modelos de entrada y salida mediante Pydantic.
- `dependencies.py`: administra la inyección de dependencias y las verificaciones de autenticación y roles.
- `mappers/`: transforma las entidades de dominio en estructuras de respuesta.
- `exception_handlers.py`: registra los manejadores de excepciones de la aplicación.

### 2.2. Capa de aplicación

Se encuentra en `app/application/` y coordina los casos de uso del sistema.

Contiene:

- `services/`: implementa servicios para gestionar citas, clientes, profesionales, servicios y autenticación.
- `puertos/`: define los contratos que deben cumplir los repositorios mediante interfaces y protocolos.

Los servicios utilizan estos contratos sin depender directamente de las implementaciones de base de datos.

### 2.3. Capa de dominio

Se encuentra en `app/domain/` y contiene las entidades y conceptos propios del sistema.

Incluye entidades como:

- Cliente.
- Profesional.
- Servicio.
- Cita.
- Detalle de cita.

También contiene modelos compartidos, como el enumerado `EstadoCita`, cuyos valores son `pendiente`, `confirmada`, `cancelada` y `completada`, además de reglas relacionadas con las contraseñas.

### 2.4. Capa de infraestructura

Se encuentra en `app/infrastructure/` y contiene los componentes relacionados con la persistencia y los servicios externos.

Sus principales directorios y archivos son:

- `models/`: define los modelos ORM utilizados para representar las tablas de la base de datos.
- `repositories/`: implementa las operaciones de consulta, creación, actualización y eliminación.
- `mappers/`: transforma los modelos de persistencia en entidades de dominio.
- `database.py`: configura la conexión y las sesiones de base de datos.
- `security.py`: contiene funciones relacionadas con la seguridad y validación de tokens.
- `recovery_mail.py`: contiene funcionalidades relacionadas con el envío de correos para recuperación de contraseñas.

## 3. Estructura general del proyecto

La organización principal del código es la siguiente:

```text
app/
├── application/
│   ├── puertos/
│   └── services/
├── domain/
│   ├── entities/
│   ├── rules/
│   └── models.py
├── infrastructure/
│   ├── mappers/
│   ├── models/
│   ├── repositories/
│   ├── database.py
│   ├── recovery_mail.py
│   └── security.py
├── presentation/
│   ├── mappers/
│   ├── routers/
│   ├── schemas/
│   │   └── dtos/
│   ├── dependencies.py
│   └── exception_handlers.py
└── main.py
```

Además, el proyecto contiene directorios para las migraciones, pruebas automatizadas, scripts y configuración de infraestructura.

## 4. Flujo de funcionamiento de una solicitud

El recorrido general de una operación sigue esta secuencia:

1. El cliente realiza una solicitud HTTP a un endpoint.
2. El router correspondiente recibe la solicitud.
3. FastAPI ejecuta las dependencias necesarias, incluyendo autenticación, autorización y acceso a la base de datos.
4. Los DTO validan la estructura de los datos recibidos.
5. El servicio de aplicación coordina la operación mediante el puerto del repositorio.
6. La implementación del repositorio ejecuta las consultas y operaciones de persistencia.
7. Los mappers transforman los datos entre los modelos ORM, las entidades de dominio y las respuestas.
8. El router entrega la respuesta HTTP correspondiente.

## 5. Ejemplo del flujo de gestión de citas

La gestión de citas permite observar cómo interactúan las distintas capas.

### 5.1. Recepción y validación

El archivo `app/presentation/routers/citas.py` define los endpoints para listar, crear, consultar, actualizar y eliminar citas.

Los datos de entrada se validan mediante los DTO definidos en `app/presentation/schemas/dtos/cita_dto.py`.

Por ejemplo, `CitaCreate` verifica que los identificadores sean positivos, que el motivo tenga una longitud permitida y que se indique al menos un servicio junto con su profesional.

### 5.2. Inyección de dependencias

El archivo `app/presentation/dependencies.py` contiene la función `obtener_servicio_cita`, que obtiene una sesión de base de datos, construye una instancia de `CitaRepository` y la entrega a `CitaServicio`.

De esta forma, el servicio recibe una implementación del contrato `CitaRepositorio`, definido en `app/application/puertos/cita_repositorio.py`.

### 5.3. Lógica de aplicación

`app/application/services/cita_servicio.py` coordina las operaciones de gestión de citas.

Entre sus responsabilidades se encuentran listar citas, calcular la información de paginación, obtener una cita por su identificador y coordinar su creación, actualización o eliminación.

### 5.4. Persistencia y validaciones

`app/infrastructure/repositories/cita_repository.py` implementa el contrato del repositorio y utiliza SQLAlchemy para interactuar con la base de datos.

Durante la creación de una cita comprueba, entre otras condiciones:

- Que el cliente exista y esté activo.
- Que la fecha de la cita sea futura.
- Que los servicios y profesionales existan y estén activos.
- Que el profesional tenga asociado el servicio solicitado.
- Que no existan conflictos de horario para el profesional.

También registra los detalles de los servicios asociados a la reserva.

Durante la actualización comprueba la disponibilidad del nuevo horario y controla las transiciones permitidas entre los estados de una cita.

### 5.5. Transformación de datos

`app/infrastructure/mappers/cita_mapper.py` transforma los datos recuperados desde la persistencia en entidades de dominio.

Por otro lado, `app/presentation/mappers/cita_response_mapper.py` prepara los datos de la entidad para construir la respuesta que recibe el cliente de la API.

## 6. Modelo de datos y persistencia

El sistema utiliza PostgreSQL para almacenar la información.

Los modelos ORM se encuentran en `app/infrastructure/models/` y representan las estructuras persistidas, incluyendo clientes, profesionales, servicios, reservas, citas, detalles de reserva, usuarios y tokens.

La relación entre profesionales y servicios se representa mediante una tabla intermedia. Las reservas permiten asociar un cliente con los detalles de los servicios solicitados y sus respectivos profesionales.

La configuración de la conexión se encuentra en `app/infrastructure/database.py`.

Las migraciones de estructura de la base de datos se administran mediante Alembic.

## 7. Seguridad y control de acceso

El sistema utiliza autenticación JWT mediante tokens Bearer.

La función `get_current_user`, ubicada en `app/presentation/dependencies.py`, valida el token recibido, comprueba que el usuario exista y se encuentre activo, y verifica que la versión del token siga siendo válida.

La función `require_role` permite restringir el acceso a determinadas operaciones según los roles autorizados.

En el caso de la gestión de citas, las operaciones de agenda requieren los roles `admin` o `recepcionista`.

El sistema también contempla funcionalidades de recuperación de contraseñas y administración de sesiones mediante tokens.

## 8. API y documentación de endpoints

La aplicación se configura en `app/main.py`, donde se registra FastAPI, se incorporan los manejadores de errores y se incluyen los routers de cada módulo.

Los principales módulos disponibles son:

- Autenticación.
- Clientes.
- Citas.
- Profesionales.
- Servicios.

FastAPI permite consultar la documentación interactiva de los endpoints mediante Swagger UI y acceder al esquema OpenAPI generado por la aplicación.

## 9. Pruebas y validación

El proyecto cuenta con pruebas automatizadas para verificar el funcionamiento de sus componentes y operaciones.

La validación realizada el 1 de diciembre de 2026 obtuvo los siguientes resultados:

| Tipo de prueba | Resultado |
|---|---:|
| Unitarias | 24 aprobadas |
| Regresión | 85 aprobadas |
| Integración con PostgreSQL | 23 aprobadas |
| End-to-end | 4 aprobadas |
| **Total** | **136 aprobadas** |

La ejecución completa finalizó sin fallos y alcanzó una cobertura de código de 87,38 %, superando el umbral establecido del 85 %.

Las evidencias de esta ejecución se encuentran en `docs/evidencias/2026-12-01/francisca/`.

## 10. Infraestructura y ejecución

El proyecto utiliza Docker para facilitar la ejecución de los servicios y PostgreSQL como base de datos.

La configuración de infraestructura y las instrucciones de ejecución se encuentran documentadas en `docs/infraestructura.md` y en el archivo principal `README.md`.

Las variables de entorno permiten configurar la conexión a la base de datos y otros parámetros necesarios para el funcionamiento de la aplicación.

## 11. Documentación complementaria

Para complementar esta documentación técnica se pueden consultar los siguientes archivos:

- `README.md`: descripción general, configuración y ejecución del proyecto.
- `docs/infraestructura.md`: configuración de infraestructura y servicios.
- `docs/diagrama-entidades.md`: representación del modelo de datos.
- `docs/informe-validacion.md`: antecedentes de validación del sistema.
- `docs/evidencias/2026-12-01/francisca/README.md`: resultados y evidencias de las pruebas realizadas el 1 de diciembre de 2026.
```