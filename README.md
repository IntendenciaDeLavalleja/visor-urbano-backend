# Visor Urbano de Lavalleja · Backend

**Proyecto de código abierto.** Visor Urbano Lavalleja es un fork y adaptación funcional de [Visor Urbano](https://gitlab.com/visorurbano), desarrollado originalmente por el Gobierno de Guadalajara, México. La reimplementación para Lavalleja se distribuye con la misma [licencia GNU AGPL v3](LICENSE.txt). Consultá el [código original, los créditos y los cambios](NOTICE.md).

**Modo de prueba.** El mapa, las fichas y los requisitos de los trámites se pueden consultar sin cuenta. Al elegir **Iniciar sesión** o **Crear cuenta**, el visor informa que el acceso está temporalmente deshabilitado. El acceso administrativo por `/admin/login` sigue disponible.

El backend controla el inicio de sesión, el registro y la recuperación de contraseña con `PUBLIC_AUTH_ENABLED=false` por defecto. Esta opción es independiente de `DEMO`. Para habilitar esos flujos, configurá `PUBLIC_AUTH_ENABLED=true`, recreá el backend y recargá la página. El frontend consulta `GET /api/v1/sesion` y solo muestra los formularios si `acceso_publico` es verdadero.

La API Flask publica cartografía, trámites y administración en `https://mapi.visorurbano.lavalleja.uy`. La [interfaz web](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend) se publica en `https://visorurbano.lavalleja.uy`. El navegador consulta directamente la API. PostgreSQL con PostGIS solo necesita conectividad privada con el backend.

## Despliegue en Coolify

Seguí la [guía de despliegue, variables y comprobación de HTTPS](docs/COOLIFY.md). Usá el [Dockerfile](Dockerfile), rama `main`, puerto interno `8000` y el dominio del backend. Configurá el origen de retorno y CORS con el dominio HTTPS del frontend, y autorizá el host de la API. El ejemplo de [variables](.env.example) presupone un único Traefik de confianza. Conservá la conexión existente a PostgreSQL, los secretos, los adjuntos y SMTP.

El control de salud de la imagen verifica `/healthz`. Antes de desplegar el frontend verificá también `/api/v1/capas`, `/api/v1/sesion` y el preflight desde el exterior. El control interno no comprueba la terminación TLS.

### Puesta en servicio

Comprobá que `/api/v1/ready` responda con `estado=disponible` y `ensayo=false` por el dominio del backend. En una instalación nueva, desde la consola privada del backend ejecutá `flask create-admin USUARIO CORREO` y escribí la contraseña cuando se solicite. Verificá el segundo factor desde `/admin/login`. El indicador `--superuser` añade el perfil de auditoría.

La instalación de producción empieza sin padrones ni trámites de prueba. Antes de habilitar la atención pública, cargá las [capas validadas](docs/DATOS.md), revisá los [trámites](docs/TRAMITES.md) y comprobá el correo, los permisos, el certificado y la recuperación. La muestra de Minas y el comando `flask ensayo` corresponden a bases de ensayo independientes.

### Persistencia y actualizaciones

Conservá los volúmenes `pgdata` y `documentos`. El proceso con UID 10001 necesita escritura en `/var/lib/visor`. Conservá también `SECRET_KEY` para las sesiones y el segundo factor. Los valores de inicialización de la base solo se aplican al crear el volumen. Evitá despliegues simultáneos sobre el mismo esquema y cambios de versión mayor de PostgreSQL sin una migración planificada.

Antes de actualizar, ensayá la [recuperación](docs/RECUPERACION.md) y registrá las versiones de ambas aplicaciones. Durante el mantenimiento actualizá primero la API y después la interfaz. Si el esquema deja de ser compatible, recuperá la base y los archivos del mismo respaldo. Programá `flask enviar-avisos`, `flask purgar-sesiones` y `flask verificar-adjuntos` según la operación del sitio.

## Ensayo local

Usá un entorno nuevo, Docker con contenedores Linux, Compose y Python 3.11 o superior. El script crea un archivo `.env` local con secretos aleatorios y se detiene si el archivo ya existe. Compose mantiene la base en una red privada y expone la API de ensayo solo en 127.0.0.1:8000.

```sh
python scripts/ensayo.py
docker compose -f compose.yaml -f compose.local.yaml up -d --build --wait
docker compose exec -T backend flask db check
docker compose exec -T backend flask ensayo
```

Continuá con el [arranque del frontend](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend#ensayo-local). El visor usa 127.0.0.1:8189 y la API 127.0.0.1:8000. Para ejecutar los recorridos ciudadanos de Playwright agregá `PUBLIC_AUTH_ENABLED=true` en el `.env` de ensayo y repetí el comando de arranque. Para detener los servicios y conservar los volúmenes usá `docker compose stop`. Mantené los volúmenes de ensayo separados de producción.

## Verificación y fuentes

Las pruebas de Python reconstruyen las tablas de `visor_test`. Ejecutalas únicamente en el entorno local de ensayo.

```sh
docker compose exec -T backend python -m pytest -q -p no:cacheprovider
docker compose exec -T backend flask routes | python scripts/contrato.py
```

- [API HTTP](docs/API.md) y [OpenAPI](docs/openapi.json)
- [Importación de cartografía](docs/DATOS.md) y [migración de datos históricos](docs/MIGRACION.md)
- [Origen de la muestra de Minas](https://github.com/NebyX1/visorurbano/blob/daf2a6b5493bd0dc539e2b776f962895aff0aac6/docs/minas.md) con información pública de la Intendencia Departamental de Lavalleja, IDE Uruguay y Dirección Nacional de Catastro
- [Créditos y dependencias de la versión de origen](https://github.com/NebyX1/visorurbano/blob/daf2a6b5493bd0dc539e2b776f962895aff0aac6/docs/CREDITOS.md)
