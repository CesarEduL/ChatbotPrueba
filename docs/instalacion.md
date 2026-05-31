# Instalación

[← Volver al README](../README.md)

## Prerrequisitos

- Python 3.8 o superior
- Cuenta de OpenAI con API key

## Paso a paso

### 1. Obtener el proyecto

```bash
git clone <url-del-repositorio>
cd Chatbot
```

O descarga y descomprime el ZIP en la carpeta del proyecto.

### 2. Entorno virtual

```bash
python -m venv venv
```

Activar el entorno:

```bash
# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar la API key

**Opción recomendada — archivo `.env`:**

```bash
# Linux / macOS
cp .env.example .env

# Windows
copy .env.example .env
```

Edita `.env` y asigna tu clave:

```env
OPENAI_API_KEY=tu-api-key-aqui
```

**Alternativa — variable de entorno del sistema:**

```bash
# Linux / macOS
export OPENAI_API_KEY="tu-api-key-aqui"

# Windows (CMD)
set OPENAI_API_KEY=tu-api-key-aqui
```

## Verificar la instalación

```bash
python diagnose.py
```

El script comprueba dependencias, el archivo `.env` y si la API key está disponible (sin mostrar la clave completa).

## Siguiente paso

→ [Uso del agente](uso.md)
