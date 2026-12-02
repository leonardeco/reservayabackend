# Auditoría del backend

Revisión de seguridad, errores silenciosos y calidad del código de `main`, con cada hallazgo comprobado contra el fuente. Resultado: 1 de severidad alta, 3 medias y 14 bajas; el resto de los reportes se descartó por no sostenerse en el código.

Verificaciones automáticas: `ruff` sin avisos, 87 pruebas en verde (cobertura 99 %), `pip-audit` sin vulnerabilidades conocidas en `requirements.txt` y `bandit` sin hallazgos de severidad media o alta.

## Hallazgos

| Severidad | Hallazgo | Dónde | Corrección propuesta |
|---|---|---|---|
| Alta (corregida) | El administrador de demostración (`laterraza` / `terraza123`) se creaba también en producción con una clave pública | `backend/seeds/seed.py`, `render.yaml` | Ahora la clave sale de `ADMIN_PASSWORD`; en producción no se crea el administrador sin ella y, si existe, su clave se rota con el valor de la variable |
| Media (corregida) | El campo `web` del perfil aceptaba cualquier esquema (por ejemplo `javascript:`) | `backend/app/schemas/panel.py` | Ahora solo acepta vacío, un dominio suelto o una URL http(s) |
| Media | `POST /restaurantes/{slug}/reservas` no tiene límite de frecuencia | `backend/app/routers/reservas.py` | Límite por IP y tope por teléfono y fecha |
| Media (corregida) | `POST /auth/login` no tenía límite de frecuencia y cada intento cuesta 200 000 iteraciones de PBKDF2 | `backend/app/routers/auth.py` | Ahora se bloquea tras 5 fallos por IP y usuario, o 20 por IP, durante 10 minutos (respuesta 429) |
| Baja | Hora de reserva fuera de la rejilla de franjas y zona horaria descartada sin aviso | `backend/app/services/reservas.py` | Validar contra las franjas y rechazar horas con zona horaria |
| Baja | Un token con caracteres no ASCII produce 500 en lugar de 401 | `backend/app/core/seguridad.py` | Comparar las firmas codificadas a bytes |
| Baja | Colisión de códigos de reserva entre restaurantes concurrentes termina en 500 | `backend/app/services/reservas.py` | Capturar `IntegrityError` y reintentar |
| Baja | Con `ENV` distinto de `prod` se usa la clave de desarrollo | `backend/app/core/config.py` | Exigir la clave cuando la base no sea SQLite |
| Baja | Las estadísticas cuentan mesas desactivadas | `backend/app/services/panel.py` | Cruzar con las mesas activas |
| Baja | Faltan pruebas de regresión: `/admin/*` sin token, token con restaurante distinto, reserva en bloqueo parcial, mesa más pequeña, ocupación por reservas pendientes | `backend/tests` | Añadir las pruebas |
| Baja | Borrar una mesa elimina sus reservas en cascada | `backend/app/models/reserva.py` | `ondelete="RESTRICT"` en una migración |

Los puntos bajos restantes (bucle con `duracion_franja_min <= 0`, rango de `TOKEN_HORAS`, N+1 en la búsqueda con fecha, escrituras simultáneas del estado de una reserva) no son explotables hoy y quedan registrados para una próxima iteración.

## Mantenimiento aplicado

- Eliminados separadores decorativos y comentarios que repetían el código.
- Eliminado un envoltorio sin lógica (`actualizar_texto_busqueda`).
- Docstrings de módulo reducidos a una línea y referencias a infraestructura que el proyecto no usa.
- README sin cifras fijas ni insignias que no se actualizan solas.
- `.gitignore` cubre las carpetas locales de herramientas.
- Colección de Postman incorporada a `docs/api/postman`.
