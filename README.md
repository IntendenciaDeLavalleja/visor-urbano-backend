# Visor Urbano de Lavalleja · Backend

**Proyecto de código abierto.** Visor Urbano Lavalleja es un fork y adaptación funcional de [Visor Urbano](https://gitlab.com/visorurbano), desarrollado originalmente por el Gobierno de Guadalajara, México. La reimplementación para Lavalleja se distribuye con la misma [licencia GNU AGPL v3](LICENSE.txt). Consultá el [código original, los créditos y los cambios](NOTICE.md).

**Modo de prueba.** El mapa, las fichas y los requisitos de los trámites se pueden consultar sin cuenta. Al elegir **Iniciar sesión** o **Crear cuenta**, el visor informa que el acceso está temporalmente deshabilitado. El acceso administrativo por `/admin/login` sigue disponible.

El backend controla el inicio de sesión, el registro y la recuperación de contraseña con `PUBLIC_AUTH_ENABLED=false` por defecto. Esta opción es independiente de `DEMO`. Para habilitar esos flujos, configurá `PUBLIC_AUTH_ENABLED=true`, recreá el backend y recargá la página. El frontend consulta `GET /api/v1/sesion` y solo muestra los formularios si `acceso_publico` es verdadero.

API Flask, administración, migraciones Alembic y PostgreSQL con PostGIS. La [interfaz web](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend) publica el mapa y reenvía `/api` y `/admin`. Los dos repositorios se despliegan por separado en el mismo servidor Docker.

## Despliegue en Coolify

1. Prepará una red Docker dedicada al entorno. Creala una sola vez en el servidor con `docker network create visor-urbano-web`. Para otro entorno usá otro nombre en `VISOR_NETWORK` en ambos proyectos. Evitá compartir esta red entre producción y vistas previas.
2. En [Coolify con Docker Compose](https://coolify.io/docs/applications/builds/docker-compose) seleccioná la rama `main`, directorio base `/` y archivo `/compose.yaml`. Dejá los servicios `backend` y `database` sin dominio y sin puertos publicados.
3. Cargá las variables de [.env.example](.env.example) en el entorno de ejecución. Asigná a `SITE_URL` el origen HTTPS del frontend sin ruta ni barra al final. Usá cuatro valores aleatorios independientes para `DB_ROOT_PASSWORD`, `DB_PASSWORD`, `MIGRATION_PASSWORD` y `SECRET_KEY`. Podés generar cada uno en una terminal privada con `python -c "import secrets; print(secrets.token_hex(32))"`. Guardalos junto a los respaldos en un gestor seguro.
4. Mantené `DEMO=0`, `FLASK_CONFIG=production` y `FORCE_HTTPS=true`. Configurá SMTP para los avisos y el segundo factor. `TRUSTED_PROXY_COUNT=2` presupone el proxy de entrada y Nginx. Comprobá que el proxy establezca `X-Forwarded-Proto` y que la cantidad de saltos coincida con el entorno.
5. Desplegá una instancia de cada servicio. El primer arranque de PostGIS crea los roles y las extensiones en un volumen vacío. Con `AUTO_MIGRATE=true`, el backend aplica las migraciones e inicializa el catálogo antes de atender solicitudes. Esperá a que ambos servicios estén saludables y ejecutá `flask db check` en el contenedor `backend`.
6. Desplegá el [frontend](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend#despliegue-en-coolify) con el mismo `VISOR_NETWORK` y `SITE_URL`. El alias interno de la API es `visor-urbano-api` en el puerto 8000. PostGIS permanece en la red privada del backend.

Si usás el Dockerfile directamente, consultá la [configuración de PostGIS, la red y los controles de salud](docs/COOLIFY.md).

### Puesta en servicio

Comprobá que `/api/v1/ready` responda con `estado=disponible` y `ensayo=false` por el dominio del frontend. No hay contraseñas predefinidas. En la consola privada del backend ejecutá `flask create-admin USUARIO CORREO` y escribí la contraseña cuando se solicite. Verificá el segundo factor desde `/admin/login`. El indicador `--superuser` añade el perfil de auditoría.

La instalación de producción empieza sin padrones ni trámites de prueba. Antes de habilitar la atención pública, cargá las [capas validadas](docs/DATOS.md), revisá los [trámites](docs/TRAMITES.md) y comprobá el correo, los permisos, el certificado y la recuperación. La muestra de Minas y el comando `flask ensayo` corresponden a bases de ensayo independientes.

### Persistencia y actualizaciones

Conservá los volúmenes `pgdata` y `documentos`. El proceso con UID 10001 necesita escritura en `/var/lib/visor`. Conservá también `SECRET_KEY` para las sesiones y el segundo factor. Los valores de inicialización de la base solo se aplican al crear el volumen. Evitá despliegues simultáneos sobre el mismo esquema y cambios de versión mayor de PostgreSQL sin una migración planificada.

Antes de actualizar, ensayá la [recuperación](docs/RECUPERACION.md) y registrá las versiones de ambas aplicaciones. Durante el mantenimiento actualizá primero la API y después la interfaz. Si el esquema deja de ser compatible, recuperá la base y los archivos del mismo respaldo. Programá `flask enviar-avisos`, `flask purgar-sesiones` y `flask verificar-adjuntos` según la operación del sitio.

## Ensayo local

Usá un entorno nuevo, Docker con contenedores Linux, Compose y Python 3.11 o superior. El script crea un archivo `.env` local con secretos aleatorios y se detiene si el archivo ya existe. La red se crea una sola vez.

```sh
docker network create visor-urbano-ensayo
python scripts/ensayo.py
docker compose up -d --build --wait
docker compose exec -T backend flask db check
docker compose exec -T backend flask ensayo
```

Continuá con el [arranque del frontend](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend#ensayo-local). Si el puerto 8189 está ocupado, definí el mismo `HTTP_PORT` en las dos terminales antes de arrancar. Para detener los servicios y conservar los volúmenes usá `docker compose stop`. Mantené los volúmenes de ensayo separados de producción.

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
