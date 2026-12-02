# Contrato de la API

El archivo `openapi.json` de esta carpeta se genera desde el backend (`backend/`) y es el contrato entre el frontend y la API REST `/api/v1`.

## Pruebas en Postman

`postman/ReservaYa-API-Pruebas.postman_collection.json` contiene 21 peticiones con pruebas (54 verificaciones) que cubren las cinco historias de usuario contra la API publicada. Para usarla:

1. En Postman: **Import** y elegir el archivo.
2. Si hace falta, cambiar la variable de colección `baseUrl` (por defecto, la API en Render) y `clave` por la `ADMIN_PASSWORD` de Render para las pruebas del panel.
3. Ejecutar la colección completa con **Run** o, desde la terminal, `npx newman run docs/api/postman/ReservaYa-API-Pruebas.postman_collection.json`.

La colección crea una reserva de prueba (HU02) y la cancela al final (HU04), así que puede ejecutarse varias veces.
