# 🤖 Agente de IA para Gestión de Restaurantes

Un agente de inteligencia artificial que gestiona restaurantes y productos mediante **OpenAI Function Calls**: horarios de apertura/cierre y disponibilidad del menú en lenguaje natural.

## ✨ Características

- **Control de horarios**: abrir/cerrar restaurantes y modificar horarios
- **Gestión de productos**: habilitar o deshabilitar ítems del menú
- **Interfaz conversacional**: comandos en lenguaje cotidiano
- **Function Calls**: integración con OpenAI para ejecutar acciones
- **Base de datos simulada**: persistencia en memoria para pruebas

## 🚀 Inicio rápido

```bash
python -m venv venv
# Activar venv (Windows: venv\Scripts\activate | Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
cp .env.example .env   # Edita .env y agrega tu OPENAI_API_KEY
python restaurant_agent.py
```

Guía detallada: [Instalación](docs/instalacion.md) · [Uso](docs/uso.md)

## 📚 Documentación

| Documento | Contenido |
|-----------|-----------|
| [Instalación](docs/instalacion.md) | Prerrequisitos, entorno virtual, dependencias y API key |
| [Uso](docs/uso.md) | Ejecución, ejemplos de comandos y salida |
| [Arquitectura](docs/arquitectura.md) | Componentes, datos de ejemplo y funciones del agente |
| [Desarrollo](docs/desarrollo.md) | Estructura del proyecto, `.env` y personalización |
| [Solución de problemas](docs/solucion-problemas.md) | Errores frecuentes y diagnóstico |
| [Contribuciones y roadmap](docs/contribuciones.md) | Licencia, soporte y funcionalidades futuras |

## 🔒 Seguridad

- **No** subas el archivo `.env` al repositorio (está en `.gitignore`).
- Usa [`.env.example`](.env.example) como plantilla; las claves van solo en `.env` local.
- El código carga la key desde variables de entorno, no desde valores fijos en el repositorio.

## 📁 Estructura del proyecto

```
Chatbot/
├── restaurant_agent.py
├── diagnose.py
├── requirements.txt
├── .env.example
├── README.md
└── docs/
    ├── instalacion.md
    ├── uso.md
    ├── arquitectura.md
    ├── desarrollo.md
    ├── solucion-problemas.md
    └── contribuciones.md
```

---

**¡Disfruta gestionando tus restaurantes con IA! 🍕🍣**
