"""
Agente de IA para Gestión de Restaurantes
Permite controlar horarios de restaurantes y productos usando OpenAI Function Calls
"""

import json
import os
import sys
from typing import Dict, List, Optional
from datetime import datetime, time
import re
import unicodedata

# Cargar variables de entorno desde .env
try:
    from dotenv import load_dotenv
    load_dotenv()  # Carga el archivo .env automáticamente
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False

# Intentar importar OpenAI con manejo de errores
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError as e:
    print(f"❌ Error importando OpenAI: {e}")
    print("\n🔧 SOLUCIONES:")
    print("1. pip install openai==1.51.2")
    print("2. python -m pip install openai==1.51.2") 
    print("3. Ejecuta: python diagnose.py")
    print("\n⚠️ El agente funcionará en modo simulación sin IA")
    OPENAI_AVAILABLE = False
    
    # Crear clase mock para testing
    class OpenAI:
        def __init__(self, api_key=None):
            pass
        
        class chat:
            class completions:
                @staticmethod
                def create(**kwargs):
                    class MockResponse:
                        def __init__(self):
                            self.choices = [type('obj', (object,), {
                                'message': type('obj', (object,), {
                                    'content': "Modo simulación: Función ejecutada correctamente",
                                    'tool_calls': None
                                })()
                            })()]
                    return MockResponse()

class RestaurantAgent:
    def __init__(self, api_key: Optional[str] = None):
        """Inicializa el agente con la API key de OpenAI"""
        
        # Prioridad de API keys: parámetro > .env > variable de entorno
        api_key = api_key or os.getenv('OPENAI_API_KEY')
        
        if OPENAI_AVAILABLE:
            self.client = OpenAI(api_key=api_key)
        else:
            self.client = OpenAI()  # Usará la clase mock
            
        self.openai_enabled = OPENAI_AVAILABLE and bool(api_key)
        self.api_key_source = self._detect_api_key_source(api_key)
        
        # Base de datos simulada
        self.restaurants = {
            "rest_001": {
                "name": "La Bella Italia",
                "is_open": False,
                "opening_time": "11:00",
                "closing_time": "22:00",
                "current_schedule": {"open": "11:00", "close": "22:00"}
            },
            "rest_002": {
                "name": "Sushi Zen",
                "is_open": False,
                "opening_time": "18:00",
                "closing_time": "23:30",
                "current_schedule": {"open": "18:00", "close": "23:30"}
            }
        }
        
        self.products = {
            "prod_001": {"name": "Pizza Margherita", "available": True, "price": 25.90, "restaurant_id": "rest_001"},
            "prod_002": {"name": "Pasta Carbonara", "available": True, "price": 22.50, "restaurant_id": "rest_001"},
            "prod_003": {"name": "Sushi Roll California", "available": True, "price": 35.00, "restaurant_id": "rest_002"},
            "prod_004": {"name": "Sashimi Salmón", "available": False, "price": 42.00, "restaurant_id": "rest_002"}
        }

    def _normalize(self, text: str) -> str:
        """Normaliza texto: minúsculas, sin acentos, sin signos, espacios colapsados."""
        if not isinstance(text, str):
            return ""
        text_nfkd = unicodedata.normalize('NFD', text)
        text_no_accents = ''.join(ch for ch in text_nfkd if unicodedata.category(ch) != 'Mn')
        text_lower = text_no_accents.lower()
        # Reemplazar separadores comunes por espacio
        text_clean = re.sub(r"[^a-z0-9áéíóúñ\s]", " ", text_lower)  # ya sin acentos, incluye ñ
        text_clean = re.sub(r"\s+", " ", text_clean).strip()
        return text_clean

    def _contains_any(self, haystack: str, needles: List[str]) -> bool:
        return any(n in haystack for n in needles)

    def _standardize_time(self, token: str) -> Optional[str]:
        """Convierte tokens de hora (10, 10:30, 1030, 10h30) a HH:MM (24h)."""
        if not token:
            return None
        m = re.match(r"^(\d{1,2})(?:[:h\.-]?(\d{1,2}))?$", token)
        if not m:
            return None
        hh = int(m.group(1))
        mm = int(m.group(2)) if m.group(2) else 0
        if hh > 24 or mm > 59:
            return None
        if hh == 24:
            hh = 0
        return f"{hh:02d}:{mm:02d}"

    def _extract_times(self, text_norm: str) -> List[str]:
        """Extrae hasta 2 horas del texto normalizado."""
        # patrones como 10, 1030, 10:30, 10.30, 10h30
        tokens = re.findall(r"\b\d{1,2}(?::|\.|h)?\d{0,2}\b", text_norm)
        hours: List[str] = []
        for tok in tokens:
            std = self._standardize_time(tok)
            if std:
                hours.append(std)
            if len(hours) >= 2:
                break
        return hours

    def _identify_restaurant(self, text_norm: str) -> Optional[str]:
        """Devuelve el ID del restaurante más probable en base a palabras clave."""
        if any(k in text_norm for k in ["bella", "italia", "la bella", "rest_001", "rest001"]):
            return "rest_001"
        if any(k in text_norm for k in ["sushi", "zen", "sushizen", "rest_002", "rest002"]):
            return "rest_002"
        return None

    def _identify_product(self, text_norm: str) -> Optional[str]:
        """Devuelve el ID del producto más probable en base a palabras clave."""
        pizza_keys = ["pizza", "margarita", "margherita"]
        pasta_keys = ["pasta", "carbonara"]
        cali_keys = ["california", "roll", "sushi roll", "california roll"]
        sashimi_keys = ["sashimi", "salmon", "salmon"]
        if self._contains_any(text_norm, pizza_keys):
            return "prod_001"
        if self._contains_any(text_norm, pasta_keys):
            return "prod_002"
        if self._contains_any(text_norm, cali_keys):
            return "prod_003"
        if self._contains_any(text_norm, sashimi_keys):
            return "prod_004"
        return None

    def _detect_api_key_source(self, api_key: str) -> str:
        """Detecta de dónde viene la API key para mostrar información útil"""
        if not api_key:
            return "no_key"
        
        # Verificar si existe archivo .env
        env_file_exists = os.path.exists('.env')
        
        if env_file_exists:
            try:
                with open('.env', 'r') as f:
                    env_content = f.read()
                if 'OPENAI_API_KEY' in env_content:
                    return "dotenv_file"
            except:
                pass
        
        return "environment"

    def toggle_restaurant_hours(self, restaurant_id: str, action: str, opening_time: str = None, closing_time: str = None) -> Dict:
        """
        Controla el horario de un restaurante
        
        Args:
            restaurant_id: ID del restaurante
            action: 'open', 'close', 'set_schedule'
            opening_time: Hora de apertura (formato HH:MM)
            closing_time: Hora de cierre (formato HH:MM)
        """
        if restaurant_id not in self.restaurants:
            return {"error": f"Restaurante {restaurant_id} no encontrado"}
        
        restaurant = self.restaurants[restaurant_id]
        
        if action == "open":
            restaurant["is_open"] = True
            return {"success": f"Restaurante {restaurant['name']} está ahora ABIERTO"}
        
        elif action == "close":
            restaurant["is_open"] = False
            return {"success": f"Restaurante {restaurant['name']} está ahora CERRADO"}
        
        elif action == "set_schedule":
            if opening_time:
                restaurant["opening_time"] = opening_time
                restaurant["current_schedule"]["open"] = opening_time
            if closing_time:
                restaurant["closing_time"] = closing_time
                restaurant["current_schedule"]["close"] = closing_time
            return {
                "success": f"Horario actualizado para {restaurant['name']}: {opening_time or restaurant['opening_time']} - {closing_time or restaurant['closing_time']}"
            }
        
        return {"error": "Acción no válida"}

    def toggle_product_availability(self, product_id: str, action: str) -> Dict:
        """
        Controla la disponibilidad de productos
        
        Args:
            product_id: ID del producto
            action: 'enable' o 'disable'
        """
        if product_id not in self.products:
            return {"error": f"Producto {product_id} no encontrado"}
        
        product = self.products[product_id]
        
        if action == "enable":
            product["available"] = True
            return {"success": f"Producto {product['name']} está ahora DISPONIBLE"}
        
        elif action == "disable":
            product["available"] = False
            return {"success": f"Producto {product['name']} está ahora NO DISPONIBLE"}
        
        return {"error": "Acción no válida"}

    def get_restaurant_status(self, restaurant_id: str = None) -> Dict:
        """Obtiene el estado actual de restaurantes"""
        if restaurant_id:
            if restaurant_id not in self.restaurants:
                return {"error": f"Restaurante {restaurant_id} no encontrado"}
            return {"restaurant": self.restaurants[restaurant_id]}
        
        return {"restaurants": self.restaurants}

    def get_products_status(self, restaurant_id: str = None) -> Dict:
        """Obtiene el estado actual de productos"""
        if restaurant_id:
            filtered_products = {
                k: v for k, v in self.products.items() 
                if v["restaurant_id"] == restaurant_id
            }
            return {"products": filtered_products}
        
        return {"products": self.products}

    def get_available_functions(self):
        """Define las funciones disponibles para OpenAI"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "toggle_restaurant_hours",
                    "description": "Controla el estado y horarios de un restaurante",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "restaurant_id": {
                                "type": "string",
                                "description": "ID del restaurante (rest_001, rest_002, etc.)"
                            },
                            "action": {
                                "type": "string",
                                "enum": ["open", "close", "set_schedule"],
                                "description": "Acción a realizar: abrir, cerrar o establecer horario"
                            },
                            "opening_time": {
                                "type": "string",
                                "description": "Hora de apertura en formato HH:MM (opcional)"
                            },
                            "closing_time": {
                                "type": "string", 
                                "description": "Hora de cierre en formato HH:MM (opcional)"
                            }
                        },
                        "required": ["restaurant_id", "action"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "toggle_product_availability",
                    "description": "Controla la disponibilidad de productos",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "product_id": {
                                "type": "string",
                                "description": "ID del producto (prod_001, prod_002, etc.)"
                            },
                            "action": {
                                "type": "string",
                                "enum": ["enable", "disable"],
                                "description": "Habilitar o deshabilitar el producto"
                            }
                        },
                        "required": ["product_id", "action"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_restaurant_status",
                    "description": "Obtiene información sobre el estado de restaurantes",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "restaurant_id": {
                                "type": "string",
                                "description": "ID específico del restaurante (opcional)"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_products_status",
                    "description": "Obtiene información sobre productos disponibles",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "restaurant_id": {
                                "type": "string",
                                "description": "Filtrar por restaurante específico (opcional)"
                            }
                        }
                    }
                }
            }
        ]

    def execute_function(self, function_name: str, arguments: Dict) -> Dict:
        """Ejecuta una función del agente"""
        if function_name == "toggle_restaurant_hours":
            return self.toggle_restaurant_hours(**arguments)
        elif function_name == "toggle_product_availability":
            return self.toggle_product_availability(**arguments)
        elif function_name == "get_restaurant_status":
            return self.get_restaurant_status(**arguments)
        elif function_name == "get_products_status":
            return self.get_products_status(**arguments)
        else:
            return {"error": f"Función {function_name} no encontrada"}

    def chat(self, message: str) -> str:
        """Procesa un mensaje del usuario usando OpenAI"""
        
        # Modo de simulación si OpenAI no está disponible
        if not OPENAI_AVAILABLE:
            return self._simulate_chat(message)
        
        # Verificar API key
        if not self.openai_enabled:
            return self._get_api_key_error_message()
        
        try:
            # Primera llamada a OpenAI
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system", 
                        "content": """Eres un agente de IA especializado en la gestión de restaurantes. 
                        Puedes controlar horarios de restaurantes (abrir/cerrar/cambiar horarios) y 
                        la disponibilidad de productos (habilitar/deshabilitar).
                        
                        Restaurantes disponibles:
                        - rest_001: La Bella Italia
                        - rest_002: Sushi Zen
                        
                        Productos disponibles:
                        - prod_001: Pizza Margherita (La Bella Italia)
                        - prod_002: Pasta Carbonara (La Bella Italia) 
                        - prod_003: Sushi Roll California (Sushi Zen)
                        - prod_004: Sashimi Salmón (Sushi Zen)
                        
                        Responde de forma amigable y profesional."""
                    },
                    {"role": "user", "content": message}
                ],
                tools=self.get_available_functions(),
                tool_choice="auto"
            )

            response_message = response.choices[0].message
            
            # Si hay function calls, ejecutarlas
            if response_message.tool_calls:
                # Agregar mensaje del asistente al historial
                messages = [
                    {
                        "role": "system", 
                        "content": "Eres un agente de IA para gestión de restaurantes."
                    },
                    {"role": "user", "content": message},
                    response_message
                ]
                
                # Ejecutar cada function call
                for tool_call in response_message.tool_calls:
                    function_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    
                    # Ejecutar función
                    function_result = self.execute_function(function_name, arguments)
                    
                    # Agregar resultado al historial
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": json.dumps(function_result)
                    })
                
                # Segunda llamada para obtener respuesta final
                final_response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages
                )
                
                return final_response.choices[0].message.content
            
            else:
                return response_message.content

        except Exception as e:
            return f"❌ Error con OpenAI: {str(e)}\n💡 Prueba en modo simulación"

    def _get_api_key_error_message(self) -> str:
        """Genera mensaje de error específico según la fuente de la API key"""
        if not DOTENV_AVAILABLE:
            return """❌ Error: python-dotenv no instalado
            
🔧 Soluciones:
1. pip install python-dotenv
2. Crea archivo .env con: OPENAI_API_KEY=tu-api-key-aqui
3. O usa: export OPENAI_API_KEY='tu-key'"""

        if not os.path.exists('.env'):
            return """❌ Error: Archivo .env no encontrado
            
🔧 Crea un archivo .env en la raíz del proyecto:
   echo "OPENAI_API_KEY=tu-api-key-aqui" > .env
   
💡 O usa variable de entorno: export OPENAI_API_KEY='tu-key'"""

        return """❌ Error: OPENAI_API_KEY no configurada
        
🔧 Opciones:
1. Agregar a .env: OPENAI_API_KEY=tu-api-key-aqui
2. Variable de entorno: export OPENAI_API_KEY='tu-key'
3. Verificar que .env esté en la raíz del proyecto"""

    def _simulate_chat(self, message: str) -> str:
        """Modo de simulación sin OpenAI para testing"""
        text = self._normalize(message)
        
        # Intenciones y sinónimos
        open_words = ["abre", "abrir", "open", "inicia", "arranca", "levanta", "apertura"]
        close_words = ["cierra", "cerrar", "close", "apaga", "termina", "clausura", "deten", "parar", "para"]
        enable_words = ["habilita", "activa", "enable", "poner", "agrega", "mostrar"]
        disable_words = ["deshabilita", "desactiva", "disable", "quita", "remueve", "oculta", "apaga"]
        status_words = ["estado", "status", "muestra", "ver", "listar", "lista", "consulta", "resumen"]
        schedule_words = ["horario", "horarios", "de ", "desde", "hasta", "a "]

        # Detección de restaurante y producto
        restaurant_id = self._identify_restaurant(text)
        product_id = self._identify_product(text)

        # 1) Horarios (set_schedule) si hay horas detectadas
        has_schedule_intent = self._contains_any(text, schedule_words)
        times = self._extract_times(text)
        if has_schedule_intent and len(times) >= 1:
            # si solo hay una hora, interpretamos como apertura; con dos como rango
            if not restaurant_id:
                return "❓ ¿Para qué restaurante? (La Bella Italia / Sushi Zen)"
            opening_time = times[0]
            closing_time = times[1] if len(times) > 1 else None
            result = self.toggle_restaurant_hours(restaurant_id, 'set_schedule', opening_time, closing_time)
            return result.get('success', result.get('error', 'Acción completada'))

        # 2) Abrir restaurante
        if self._contains_any(text, open_words):
            if not restaurant_id:
                restaurant_id = self._identify_restaurant(text + " la bella italia") if "italia" in text else self._identify_restaurant(text)
            if not restaurant_id:
                return "❓ ¿Qué restaurante quieres abrir? (La Bella Italia / Sushi Zen)"
            result = self.toggle_restaurant_hours(restaurant_id, 'open')
            return f"🟢 {result.get('success', result.get('error', 'Acción completada'))}"

        # 3) Cerrar restaurante
        if self._contains_any(text, close_words):
            if not restaurant_id:
                return "❓ ¿Qué restaurante quieres cerrar? (La Bella Italia / Sushi Zen)"
            result = self.toggle_restaurant_hours(restaurant_id, 'close')
            return f"🔴 {result.get('success', result.get('error', 'Acción completada'))}"

        # 4) Habilitar producto
        if self._contains_any(text, enable_words):
            if not product_id:
                return "❓ ¿Qué producto quieres habilitar? (pizza, pasta, california roll, sashimi)"
            result = self.toggle_product_availability(product_id, 'enable')
            return f"✅ {result.get('success', result.get('error', 'Acción completada'))}"

        # 5) Deshabilitar producto
        if self._contains_any(text, disable_words):
            if not product_id:
                return "❓ ¿Qué producto quieres deshabilitar? (pizza, pasta, california roll, sashimi)"
            result = self.toggle_product_availability(product_id, 'disable')
            return f"❌ {result.get('success', result.get('error', 'Acción completada'))}"

        # 6) Consultas de estado
        if self._contains_any(text, status_words):
            if any(word in text for word in ["restaurante", "restaurantes", "local", "locales", "restaurant"]):
                result = self.get_restaurant_status()
                return f"📊 Estado de restaurantes:\n{json.dumps(result, indent=2, ensure_ascii=False)}"
            if any(word in text for word in ["producto", "productos", "menu", "men\u00fa", "carta", "platos"]):
                result = self.get_products_status()
                return f"📦 Estado de productos:\n{json.dumps(result, indent=2, ensure_ascii=False)}"

        return (
            "🤖 MODO SIMULACIÓN ACTIVA (sin OpenAI)\n\n"
            "Ejemplos:\n"
            "• abre italia / abre sushi\n"
            "• cierra italia / cierra sushi\n"
            "• pon horario italia de 10 a 23:30\n"
            "• habilita pizza / deshabilita pasta\n"
            "• ver estado restaurantes / ver productos\n\n"
            "💡 Para funcionalidad completa: pip install openai==1.51.2"
        )


def main():
    """Función principal para interacción por consola"""
    print("🤖 Agente de Gestión de Restaurantes")
    print("="*50)
    
    # Verificar python-dotenv
    if not DOTENV_AVAILABLE:
        print("⚠️  python-dotenv no disponible")
        print("💡 Instala con: pip install python-dotenv")
    
    # Verificar estado de OpenAI
    if not OPENAI_AVAILABLE:
        print("⚠️  OpenAI no disponible - Ejecutando en MODO SIMULACIÓN")
        print("💡 Para funcionalidad completa:")
        print("   1. pip install openai==1.51.2")
        print("   2. Crea archivo .env con tu API key")
        print("   3. python diagnose.py  # para diagnosticar problemas")
    else:
        # Verificar archivo .env
        env_exists = os.path.exists('.env')
        api_key = os.getenv('OPENAI_API_KEY')
        
        if env_exists and api_key:
            masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
            print(f"✅ Archivo .env encontrado - API Key: {masked_key}")
            print("✅ OpenAI configurado correctamente - MODO COMPLETO")
        elif env_exists:
            print("⚠️  Archivo .env encontrado pero sin OPENAI_API_KEY válida")
            print("💡 Agrega a .env: OPENAI_API_KEY=tu-api-key-aqui")
        else:
            print("⚠️  Archivo .env no encontrado - Ejecutando en MODO SIMULACIÓN")
            print("💡 Crea archivo .env: echo 'OPENAI_API_KEY=tu-key' > .env")
    
    agent = RestaurantAgent()
    
    print(f"\n🔑 Estado API Key: {agent.api_key_source}")
    
    print("\n📋 Comandos disponibles:")
    print("• Abrir/cerrar restaurante: 'abre el restaurante La Bella Italia'")
    print("• Cambiar horarios: 'cambia el horario de Sushi Zen de 17:00 a 23:00'") 
    print("• Habilitar/deshabilitar producto: 'deshabilita la Pizza Margherita'")
    print("• Ver estado: 'muéstrame el estado de los restaurantes'")
    print("• Salir: 'salir' o 'quit'")
    
    if not OPENAI_AVAILABLE or not agent.openai_enabled:
        print("\n🔧 COMANDOS DE SIMULACIÓN:")
        print("• 'abre La Bella Italia' / 'abre Sushi Zen'")
        print("• 'cierra La Bella Italia' / 'cierra Sushi Zen'")
        print("• 'habilita pizza' / 'deshabilita pizza'")
        print("• 'muestra estado restaurantes'")
    
    print("\n💬 ¡Comienza a chatear!")
    print("-" * 50)
    
    while True:
        try:
            user_input = input("\n👤 Tú: ").strip()
            
            if user_input.lower() in ['salir', 'quit', 'exit']:
                print("👋 ¡Hasta luego!")
                break
            
            if not user_input:
                continue
            
            print("🤖 Agente: ", end="")
            response = agent.chat(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            print("💡 Ejecuta 'python diagnose.py' para diagnosticar problemas")

if __name__ == "__main__":
    main()