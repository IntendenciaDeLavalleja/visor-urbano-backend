"""Configuración local, sin credenciales predeterminadas ni sobreescritura."""

import secrets
from pathlib import Path

with Path(".env").open("x", encoding="utf-8") as env:
    for name in (
        "DB_ROOT_PASSWORD",
        "MIGRATION_PASSWORD",
        "DB_PASSWORD",
        "SECRET_KEY",
    ):
        print(name, secrets.token_hex(32), sep="=", file=env)
    print("DEMO=1", file=env)
    print("SITE_URL=http://127.0.0.1:8189", file=env)
    print("FLASK_CONFIG=development", file=env)
    print("FORCE_HTTPS=false", file=env)
    print("TRUSTED_PROXY_COUNT=0", file=env)
    print(
        "CORS_ALLOWED_ORIGINS=http://localhost:8189,"
        "http://localhost:5173,http://127.0.0.1:5173",
        file=env,
    )
