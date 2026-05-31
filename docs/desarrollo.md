# Desarrollo

[← Volver al README](../README.md) · [Arquitectura](arquitectura.md) · [Solución de problemas](solucion-problemas.md)

## Estructura del proyecto

```
Chatbot/
├── restaurant_agent.py    # Agente principal
├── diagnose.py            # Diagnóstico de entorno y API key
├── requirements.txt       # Dependencias Python
├── .env.example           # Plantilla de configuración (versionada)
├── .env                   # Configuración local (no versionar)
├── README.md
└── docs/                  # Documentación
```

## Variables de entorno

Copia `.env.example` a `.env` y edita los valores:

| Variable | Obligatoria | Descripción |
|----------|-------------|-------------|
| `OPENAI_API_KEY` | Sí | Clave de la API de OpenAI |
| `DEBUG` | No | Reservada (`false` por defecto) |
| `LOG_LEVEL` | No | Reservada (`info` por defecto) |

Ejemplo de `.env`:

```env
OPENAI_API_KEY=tu-api-key-aqui
DEBUG=false
LOG_LEVEL=info
```

El agente usa `python-dotenv` para cargar `.env` al iniciar (`load_dotenv()` en `restaurant_agent.py`).

## Agregar restaurantes o productos

En `restaurant_agent.py`, dentro de `RestaurantAgent.__init__`, extiende los diccionarios `self.restaurants` y `self.products`:

```python
self.restaurants = {
    "rest_003": {
        "name": "Nuevo Restaurante",
        "is_open": False,
        "opening_time": "12:00",
        "closing_time": "21:00",
        "current_schedule": {"open": "12:00", "close": "21:00"}
    }
}
```

Asegúrate de que los IDs referenciados en productos coincidan con los de restaurantes.

## Script de diagnóstico

```bash
python diagnose.py
```

Comprueba Python, paquetes instalados, presencia de `.env` y carga de `OPENAI_API_KEY` (clave enmascarada en la salida).

## Buenas prácticas de seguridad

- No commits de `.env` ni de claves en código fuente.
- No pegues API keys en issues, chats o README.
- Rota la clave en [platform.openai.com](https://platform.openai.com/api-keys) si se filtró por error.
