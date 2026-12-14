FROM postgis/postgis:17-3.5@sha256:01a6a70e41e6c4467c8f55f6063555ed72db2d6662cd0d571040d42eadaeb6f6
COPY --chmod=0755 iniciar.sh /docker-entrypoint-initdb.d/99-visor.sh
HEALTHCHECK --interval=5s --timeout=3s --retries=15 \
    CMD pg_isready -h 127.0.0.1 -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-visor}" -t 2 || exit 1
