"""
Script de diagnóstico para problemas con OpenAI
"""

import sys
import os
import subprocess

def check_python_version():
    print("🐍 Verificando versión de Python...")
    print(f"   Versión: {sys.version}")
    print(f"   Ejecutable: {sys.executable}")

def check_pip():
    print("\n📦 Verificando pip...")
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True)
        print(f"   {result.stdout.strip()}")
    except Exception as e:
        print(f"   ❌ Error con pip: {e}")

def check_openai_installation():
    print("\n🔍 Verificando instalación de OpenAI...")
    
    # Método 1: Importar directamente
    try:
        import openai
        print(f"   ✅ OpenAI importado correctamente")
        print(f"   📍 Ubicación: {openai.__file__}")
        print(f"   🏷️ Versión: {openai.__version__}")
        return True
    except ImportError as e:
        print(f"   ❌ Error al importar: {e}")
        return False
    except AttributeError:
        print(f"   ⚠️ OpenAI importado pero sin versión disponible")
        return True

def check_installed_packages():
    print("\n📋 Verificando paquetes instalados...")
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "list"], 
                              capture_output=True, text=True)
        lines = result.stdout.split('\n')
        openai_found = False
        
        for line in lines:
            if 'openai' in line.lower():
                print(f"   📦 {line}")
                openai_found = True
        
        if not openai_found:
            print("   ❌ OpenAI no encontrado en paquetes instalados")
            
    except Exception as e:
        print(f"   ❌ Error verificando paquetes: {e}")

def check_virtual_environment():
    print("\n🏠 Verificando entorno virtual...")
    
    # Verificar si estamos en un venv
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    
    if in_venv:
        print("   ✅ Ejecutándose en entorno virtual")
        print(f"   📍 Prefix: {sys.prefix}")
    else:
        print("   ⚠️ No se detectó entorno virtual")
        print("   💡 Recomendación: Usar entorno virtual")

def check_environment_variables():
    print("\n🔑 Verificando configuración de API Key...")
    
    # Verificar python-dotenv
    try:
        import dotenv
        print("   ✅ python-dotenv disponible")
        
        # Cargar .env si existe
        if os.path.exists('.env'):
            print("   ✅ Archivo .env encontrado")
            dotenv.load_dotenv()
            
            # Leer contenido del .env
            try:
                with open('.env', 'r') as f:
                    env_content = f.read()
                    
                if 'OPENAI_API_KEY' in env_content:
                    print("   ✅ OPENAI_API_KEY encontrada en .env")
                    # Verificar si se cargó correctamente
                    api_key = os.getenv('OPENAI_API_KEY')
                    if api_key:
                        masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
                        print(f"   ✅ API Key cargada: {masked_key}")
                    else:
                        print("   ⚠️ API Key no se cargó correctamente desde .env")
                else:
                    print("   ❌ OPENAI_API_KEY no encontrada en .env")
                    
            except Exception as e:
                print(f"   ❌ Error leyendo .env: {e}")
        else:
            print("   ⚠️ Archivo .env no encontrado")
            
    except ImportError:
        print("   ❌ python-dotenv no instalado")
    
    # Verificar variable de entorno del sistema
    system_key = os.getenv('OPENAI_API_KEY')
    if system_key:
        masked_key = system_key[:8] + "..." + system_key[-4:] if len(system_key) > 12 else "***"
        print(f"   ℹ️ Variable de entorno del sistema: {masked_key}")
    else:
        print("   ℹ️ No hay variable de entorno del sistema")

def create_sample_env():
    print("\n📝 Creando archivo .env de ejemplo...")
    
    env_content = """# Copia este archivo a .env y completa los valores

# Obligatorio: API key de OpenAI
OPENAI_API_KEY=

# Opcional
DEBUG=false
LOG_LEVEL=info
"""
    
    try:
        with open('.env.example', 'w') as f:
            f.write(env_content)
        print("   ✅ Archivo .env.example creado")
        print("   💡 Copia .env.example a .env y agrega tu API key")
        print("   💡 Comando: cp .env.example .env")
        
    except Exception as e:
        print(f"   ❌ Error creando .env.example: {e}")

def suggest_solutions():
    print("\n💡 SOLUCIONES SUGERIDAS:")
    print("="*50)
    
    print("\n1️⃣ CONFIGURAR ARCHIVO .env (RECOMENDADO):")
    print("   echo 'OPENAI_API_KEY=tu-api-key-aqui' > .env")
    print("   # O crea el archivo manualmente:")
    print("   # nano .env")
    print("   # Agrega: OPENAI_API_KEY=sk-tu-key-aqui")
    
    print("\n2️⃣ REINSTALAR DEPENDENCIAS:")
    print("   pip install openai==1.51.2 python-dotenv==1.0.1")
    
    print("\n3️⃣ VERIFICAR ENTORNO VIRTUAL:")
    print("   python -m venv venv")
    print("   # Windows: venv\\Scripts\\activate")
    print("   # macOS/Linux: source venv/bin/activate")
    print("   pip install -r requirements.txt")
    
    print("\n4️⃣ VARIABLE DE ENTORNO (ALTERNATIVA):")
    print("   export OPENAI_API_KEY='tu-api-key-aqui'  # Linux/macOS")
    print("   set OPENAI_API_KEY=tu-api-key-aqui       # Windows")
    
    print("\n5️⃣ LIMPIAR CACHE DE PIP:")
    print("   pip cache purge")
    print("   pip install --no-cache-dir -r requirements.txt")
    
    print("\n6️⃣ VERIFICAR ESTRUCTURA DEL PROYECTO:")
    print("   restaurant-agent/")
    print("   ├── restaurant_agent.py")
    print("   ├── diagnose.py") 
    print("   ├── requirements.txt")
    print("   ├── .env              # ← Tu archivo de configuración")
    print("   └── README.md")

def main():
    print("🔧 DIAGNÓSTICO DEL SISTEMA - Agente de Restaurantes")
    print("="*60)
    
    check_python_version()
    check_pip()
    check_virtual_environment()
    check_installed_packages()
    check_openai_installation()
    check_environment_variables()
    create_sample_env()
    suggest_solutions()
    
    print("\n" + "="*60)
    print("📞 Si el problema persiste, comparte este output completo")
    print("💡 Recuerda: El archivo .env debe estar en la raíz del proyecto")

if __name__ == "__main__":
    main()