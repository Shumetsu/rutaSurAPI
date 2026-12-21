# Registro de uso de IA en el desarrollo

> Completa esta sección con tu propia experiencia. Esto es un borrador con los puntos que debes revisar.

## Herramienta utilizada
Claude (Anthropic), como apoyo para estructurar el proyecto y revisar buenas prácticas.

## Para qué se usó
1. Estructura inicial del proyecto y configuración de DRF con SimpleJWT.
2. Diseño de serializers con validaciones (`validate_<campo>` y `validate`).
3. Diseño del control de acceso por roles (grupos de Django + clases de permiso).
4. Armado de la colección de pruebas.

## Recomendaciones de seguridad sugeridas por la IA (y qué se aplicó)
| Recomendación | Aplicada |
|---|---|
| Tokens de acceso de vida corta (30 min) y refresh de 1 día | Sí |
| Permisos por rol en cada endpoint (401 sin token, 403 sin permiso) | Sí |
| Exigir autenticación por defecto en todo el proyecto | Sí (`IsAuthenticated` global) |
| Solo respuestas/entradas JSON | Sí (`JSONRenderer` y `JSONParser`) |
| `DEBUG=False` y `ALLOWED_HOSTS` definidos en producción | Pendiente de despliegue |

## Revisión crítica
Describe aquí qué verificaste tú mismo, qué cambiaste respecto de lo sugerido y qué aprendiste.
