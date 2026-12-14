# Visor Urbano en Coolify

El navegador accede directamente a dos aplicaciones independientes. En cada una, Traefik termina HTTPS y envía la petición al puerto interno de la imagen. La conexión entre la API y PostGIS permanece privada. Conservá los volúmenes y las credenciales existentes.

| Aplicación | Dominio público | Puerto interno | Healthcheck de la imagen |
| --- | --- | --- | --- |
| Backend | `https://mapi.visorurbano.lavalleja.uy` | 8000 | `/healthz` en Flask, PostGIS y versión del esquema |
| Frontend | `https://visorurbano.lavalleja.uy` | 8080 | `/healthz` en Nginx |

## 1. Backend

1. En Coolify abrí la aplicación **visor-urbano-backend**, rama `main`. Usá **Dockerfile**, ruta base `/`, archivo `/Dockerfile` y el dominio y puerto de la tabla. El dominio se enruta a la raíz de la API para incluir también `/admin/login`. Evitá publicar el puerto 8000 directamente en Internet.
2. En **Environment Variables** comprobá las siguientes variables de ejecución. El ejemplo corresponde a un único Traefik de confianza entre el público y Gunicorn.

   ```dotenv
   FLASK_CONFIG=production
   DEMO=0
   SITE_URL=https://visorurbano.lavalleja.uy
   ALLOWED_HOSTS=mapi.visorurbano.lavalleja.uy
   CORS_ALLOWED_ORIGINS=https://visorurbano.lavalleja.uy
   FORCE_HTTPS=true
   TRUSTED_PROXY_COUNT=1
   PUBLIC_AUTH_ENABLED=false
   ```

   `SITE_URL` es el origen exacto del visor, sin ruta ni barra final. Flask ya lo incluye en CORS. La línea de CORS lo deja explícito. `ALLOWED_HOSTS` contiene el nombre del host de la API sin esquema ni puerto. No agregues comodines.
3. Conservá `SECRET_KEY` (al menos 32 caracteres), `DATABASE_URI` y `MIGRATION_DATABASE_URI` para los respectivos roles, o la configuración equivalente con `DB_HOST`, `DB_PORT`, `APP_PASSWORD` (también admite `DB_PASSWORD`) y `MIGRATION_PASSWORD` para la base `visor`. Conservá la política existente de `AUTO_MIGRATE`, PostgreSQL con PostGIS y pg_trgm, y el volumen de documentos en `/var/lib/visor` con escritura para el UID 10001. Esta actualización de comunicación no incluye cambios de esquema.
4. Mantené los valores SMTP de [la configuración del backend](../.env.example) para recuperación, avisos y el segundo factor por correo. Comprobá el remitente y el método de cifrado. TLS y SSL son excluyentes. La administración sigue disponible con el acceso público deshabilitado.
5. Guardá y redesplegá el backend. Esperá a que esté saludable y comprobá las rutas públicas antes de actualizar la interfaz.

## 2. Verificar el recorrido HTTPS

Desde una terminal fuera de los contenedores, ejecutá estos comandos con curl. En PowerShell usá `curl.exe`.

```sh
curl -i https://mapi.visorurbano.lavalleja.uy/api/v1/ready
curl -i -H "Origin: https://visorurbano.lavalleja.uy" https://mapi.visorurbano.lavalleja.uy/api/v1/capas
curl -i -H "Origin: https://visorurbano.lavalleja.uy" https://mapi.visorurbano.lavalleja.uy/api/v1/sesion
curl -i -X OPTIONS -H "Origin: https://visorurbano.lavalleja.uy" -H "Access-Control-Request-Method: DELETE" -H "Access-Control-Request-Headers: X-CSRF-Token" https://mapi.visorurbano.lavalleja.uy/api/v1/sesion
```

Los tres GET deben devolver 200. En producción `ready` informa `ensayo=false`. El catálogo puede tener `items=[]`. Sin cookie, la sesión devuelve `usuario=null`. El preflight debe devolver 204. Las respuestas con el origen autorizado incluyen `Access-Control-Allow-Origin` con el origen exacto y `Access-Control-Allow-Credentials: true`. En el preflight se admite `X-CSRF-Token`.

### Diagnosticar un 404

- **Solo funciona la salud.** [El control de transporte](../app/config.py) exceptúa `/healthz`, `/api/v1/live` y `/api/v1/ready`. Con HTTPS obligatorio devuelve 404 en las demás rutas, incluso OPTIONS, si Flask recibe el esquema HTTP. Se puede reproducir omitiendo la cabecera de protocolo o deshabilitando la confianza en el proxy. En esas circunstancias Flask tampoco agrega HSTS. Un healthcheck verde confirma la disponibilidad interna y deja pendiente la comprobación del dominio.
- **Revisar Traefik.** Debe enviar el Host de la API y fijar `X-Forwarded-Proto: https` al terminar TLS. Revisá que ningún middleware lo quite o reemplace por `http`. La cabecera debe provenir del proxy de confianza, nunca del cliente. [ProxyFix](https://werkzeug.palletsprojects.com/en/stable/middleware/proxy_fix/) está desactivado con `TRUSTED_PROXY_COUNT=0`. Con un valor positivo este proyecto confía en el último valor de protocolo y emplea el número configurado para las direcciones de cliente. Ajustá ese número a la cadena real. Cambiar 2 por 1 por sí solo no corrige una cabecera de protocolo ausente. Mantené `FORCE_HTTPS=true`.
- **También falla la salud pública.** Revisá primero el dominio, el certificado, el puerto, la regla de enrutamiento y `ALLOWED_HOSTS`. Si falla también `/healthz` interno, verificá la conexión a PostGIS y el estado de las migraciones. Un origen no autorizado produce 403. Las rutas privadas sin sesión pueden devolver 404 intencionalmente.

## 3. Frontend

En **visor-urbano-frontend** usá `main`, **Dockerfile**, directorio `/`, archivo `/Dockerfile`, dominio y puerto de la tabla. Dejá una sola [variable de compilación](https://coolify.io/docs/applications/configuration/environment-variables) de la aplicación. Marcá **Build Variable**, guardá y reconstruí la imagen.

```dotenv
VITE_API_BASE_URL=https://mapi.visorurbano.lavalleja.uy/api/v1
```

La [interfaz](https://github.com/IntendenciaDeLavalleja/visor-urbano-frontend#despliegue-en-coolify) y su política CSP incorporan el origen en la compilación. El navegador consulta la API sin pasar por Nginx. No se requieren redes compartidas, alias de contenedores ni secretos en el frontend.

## 4. Comprobar la aplicación

- Abrí el visor, recargá `/verificar`, comprobá el catálogo y, si hay capas publicadas, consultá una ficha y descargá sus archivos. Con el acceso público deshabilitado, **Iniciar sesión** y **Crear cuenta** deben indicar **Modo de prueba**.
- Abrí [el login administrativo](https://mapi.visorurbano.lavalleja.uy/admin/login). Completá ambos factores. El backend redirige por `/admin/dashboard` al visor en `/?gestion=1`. [La directiva form-action](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/form-action) incluye el destino de ese retorno solo en el paso del segundo factor. Recargá el panel y cerrá sesión. Las cookies siguen limitadas al host de la API y las escrituras autenticadas requieren CSRF.
- Comprobá el commit de cada imagen y los dos [controles de salud](https://coolify.io/docs/applications/configuration/health-checks). Conservá los respaldos y la programación de las tareas de mantenimiento del backend.
