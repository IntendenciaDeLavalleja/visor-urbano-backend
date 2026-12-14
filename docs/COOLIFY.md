# Visor Urbano en Coolify

El [despliegue con Compose](../README.md#despliegue-en-coolify) crea la API y PostGIS desde este repositorio. El [frontend](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend#despliegue-en-coolify) se despliega aparte. Si elegís el [Dockerfile](../Dockerfile) en Coolify, la imagen del backend ejecuta únicamente la API. En ese caso prepará la base y la red por separado.

## Desplegar las imágenes por separado

1. **Base de datos.** Usá una base PostgreSQL con las extensiones `postgis` y `pg_trgm`. En una instalación nueva, la [imagen de la base](../database/Dockerfile) ejecuta [iniciar.sh](../database/iniciar.sh) sobre un volumen vacío. Configurá `POSTGRES_DB=visor`, `POSTGRES_PASSWORD`, `APP_PASSWORD`, `MIGRATION_PASSWORD` y `DEMO=0`. Conservá el volumen en `/var/lib/postgresql/data`. En una base existente, comprobá las extensiones y los permisos de los dos roles antes de migrar.
2. **API.** Usá el puerto interno `8000` y almacenamiento persistente en `/var/lib/visor` con escritura para el UID 10001. Configurá `SITE_URL` con el origen HTTPS del frontend y `SECRET_KEY` con un valor privado de al menos 32 caracteres. Para la base `visor`, indicá `DB_HOST`, `DB_PORT`, `APP_PASSWORD` y `MIGRATION_PASSWORD`. También podés indicar `DATABASE_URI` y `MIGRATION_DATABASE_URI` con los roles de aplicación y migración respectivamente. Con `AUTO_MIGRATE=true` la API migra el esquema e inicializa el catálogo antes de escuchar peticiones.
3. **Frontend.** Usá el puerto interno `8080`, el mismo `SITE_URL` y `PUBLIC_API_BASE_URL=/api/v1`. Conectá la API y Nginx a una red compartida. Ajustá `BACKEND_URL` al nombre interno de la API en esa red, por ejemplo `http://visor-urbano-api:8000`. La base solo necesita conectividad con la API.
4. **Dominio.** Publicá el frontend por HTTPS. Nginx reenvía `/api` y `/admin` al backend. Si la API también recibe peticiones con un dominio propio, agregá ese nombre a `ALLOWED_HOSTS` del backend sin protocolo ni puerto. Ajustá `TRUSTED_PROXY_COUNT` a la cadena real de proxies.

En producción mantené `FLASK_CONFIG=production`, `DEMO=0` y `FORCE_HTTPS=true`. Con `PUBLIC_AUTH_ENABLED=false` el acceso público a cuentas sigue deshabilitado aunque la aplicación esté en producción.

## Comprobar los servicios

| Servicio | Control de la imagen | Qué verifica |
| --- | --- | --- |
| PostGIS | `pg_isready` en `127.0.0.1` | PostgreSQL acepta conexiones. |
| API | `http://127.0.0.1:8000/healthz` | Flask responde, la consulta a PostGIS funciona y el esquema tiene la versión esperada. |
| Frontend | `http://127.0.0.1:8080/healthz` | Nginx responde en el puerto interno. |

Las tres imágenes incluyen `HEALTHCHECK`. Para aplicar un cambio del Dockerfile, construí y desplegá la nueva imagen. Si Coolify tiene un control personalizado activo, este reemplaza al de la imagen. Consultá la [guía de healthchecks de Coolify](https://coolify.io/docs/applications/configuration/health-checks).

Si aparece **Running (no healthcheck)**, comprobá el commit que se desplegó y la configuración del contenedor. Si el dominio devuelve **503**, revisá los logs de ejecución y probá estas dos consultas en la terminal del backend.

```sh
python -c "from urllib.request import urlopen; print(urlopen('http://127.0.0.1:8000/api/v1/live', timeout=4).read().decode())"
python -c "from urllib.request import urlopen; print(urlopen('http://127.0.0.1:8000/healthz', timeout=4).read().decode())"
```

Si solo responde `live`, revisá la conexión a PostgreSQL, PostGIS y las migraciones. Si ambas consultas funcionan dentro del contenedor, comprobá el puerto de destino, la red y el enrutamiento del proxy. Para validar el recorrido completo, consultá `/api/v1/ready` desde el dominio del frontend.

## Verificación en destino

- Comprobá el certificado y `/api/v1/ready` con `ensayo` en `false`. Probá el mapa en `/`, la verificación de documentos en `/verificar`, el catálogo, una búsqueda y una ficha con datos cargados.
- Sin sesión, solo `/admin/login` debe abrir el acceso administrativo. Verificá un **404 sin redirección** en `/admin`, `/admin/dashboard`, `/admin/login/`, una ruta inexistente y `/api/v1/usuarios`. El mapa y los servicios públicos siguen disponibles. Con el acceso público deshabilitado, comprobá que **Iniciar sesión** y **Crear cuenta** muestren **Modo de prueba** sin pedir credenciales.
- Verificá el segundo factor, la diferencia de permisos en auditoría y el cierre de sesión. Comprobá que un reinicio conserve los registros y adjuntos. Ensayá la [recuperación](RECUPERACION.md) en un destino aislado.
- Las tareas `flask enviar-avisos`, `flask purgar-sesiones` y `flask verificar-adjuntos` se ejecutan dentro del backend existente. Su programación queda a cargo del entorno de operación.
