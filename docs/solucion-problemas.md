# Solución de problemas

[← Volver al README](../README.md) · [Instalación](instalacion.md) · [Desarrollo](desarrollo.md)

## Diagnóstico rápido

```bash
python diagnose.py
```

## Errores frecuentes

### "Please set your OPENAI_API_KEY" / API key no configurada

1. Comprueba que existe `.env` en la raíz del proyecto.
2. Debe contener una línea válida: `OPENAI_API_KEY=tu-key-aqui` (sin comillas vacías).
3. Vuelve a ejecutar tras guardar el archivo.

```bash
cp .env.example .env
# Edita .env con tu clave real
```

### Archivo `.env` no encontrado

```bash
# Linux / macOS
cp .env.example .env

# Windows
copy .env.example .env
```

O créalo manualmente con al menos `OPENAI_API_KEY=...`.

### `python-dotenv` no instalado

```bash
pip install python-dotenv
# o
pip install -r requirements.txt
```

### `Module not found` (openai u otros)

```bash
pip install --upgrade openai python-dotenv
pip install -r requirements.txt
```

Activa el entorno virtual antes de instalar.

### Permisos de ejecución (Linux / macOS)

```bash
chmod +x restaurant_agent.py
python restaurant_agent.py
```

## Seguridad: claves en el repositorio

Si accidentalmente subiste una API key:

1. Revócala y genera una nueva en OpenAI.
2. Elimínala del historial de Git si hizo commit (o contacta al administrador del repo).
3. Usa solo `.env` local; nunca valores reales en `.py`, `.md` o `.env.example`.

## Más ayuda

- [Instalación](instalacion.md)
- [Documentación de OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling)
- [Contribuciones y soporte](contribuciones.md)
