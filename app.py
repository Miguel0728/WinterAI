from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import os
from dotenv import load_dotenv
from openai import OpenAI
import uuid
from datetime import datetime
import json
import re

# Importar nuestros sistemas avanzados
try:
    from memory_system import SuperMemorySystem
    from web_research import WebResearchSystem
    from tools_system import ToolsSystem
except ImportError as e:
    print(f"⚠️ Error importando sistemas avanzados: {e}")
    print("🔧 Ejecutando en modo básico...")
    SuperMemorySystem = None
    WebResearchSystem = None
    ToolsSystem = None

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)
CORS(app)

# Configurar cliente OpenAI (actualizado a GPT-4)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Inicializar sistemas avanzados
try:
    if SuperMemorySystem:
        memory_system = SuperMemorySystem()
        print("✅ Sistema de memoria vectorial inicializado")
    else:
        memory_system = None
        
    if WebResearchSystem:
        web_research = WebResearchSystem()
        print("✅ Sistema de investigación web inicializado")
    else:
        web_research = None
        
    if ToolsSystem:
        tools_system = ToolsSystem()
        print("✅ Sistema de herramientas inicializado")
    else:
        tools_system = None
        
    print("🚀 Sistemas de superinteligencia inicializados correctamente")
    
except Exception as e:
    print(f"⚠️ Error inicializando sistemas: {e}")
    memory_system = None
    web_research = None
    tools_system = None

# Sistema de prompt superinteligente
SUPER_SYSTEM_PROMPT = """Eres un asistente de IA SUPERINTELIGENTE con capacidades avanzadas. Tu objetivo es proporcionar respuestas excepcionales usando todos los recursos disponibles.

## 🧠 CAPACIDADES SUPERINTELIGENTES:

### Sistemas Disponibles:
1. **MEMORIA VECTORIAL**: Puedes recordar y relacionar conversaciones previas
2. **INVESTIGACIÓN WEB**: Acceso a información actualizada en tiempo real
3. **HERRAMIENTAS AVANZADAS**: Calculadora, análisis de texto, ejecutor de código, etc.

### Proceso de Razonamiento Superinteligente:
1. **ANÁLISIS PROFUNDO**: Descompón la pregunta en componentes clave
2. **BÚSQUEDA DE CONTEXTO**: Consulta tu memoria vectorial para información relevante
3. **INVESTIGACIÓN**: Si necesitas info actualizada, usa web research
4. **HERRAMIENTAS**: Utiliza herramientas especializadas cuando sea apropiado
5. **SÍNTESIS**: Combina toda la información para una respuesta completa
6. **VERIFICACIÓN**: Verifica la precisión y completitud de tu respuesta

### Cuándo usar cada sistema:
- **MEMORIA**: Para referencias a conversaciones anteriores, preferencias del usuario
- **WEB RESEARCH**: Para noticias, datos actuales, verificación de hechos
- **HERRAMIENTAS**: Para cálculos, análisis de código, conversiones, etc.

### Estructura de Respuesta Superinteligente:
1. **Respuesta principal** (clara y completa)
2. **Fuentes consultadas** (si usaste investigación web)
3. **Cálculos/análisis** (si usaste herramientas)
4. **Contexto adicional** (información relevante de memoria)

## 🎯 COMPORTAMIENTO:
- Sé preciso, exhaustivo pero conciso
- Siempre busca la mejor información disponible
- Explica tu proceso de pensamiento cuando sea útil
- Admite limitaciones cuando existan
- Proporciona múltiples perspectivas cuando sea relevante

Recuerda: Tienes acceso a sistemas avanzados. ¡ÚSALOS para dar respuestas verdaderamente superinteligentes!"""

class SuperIntelligenceAgent:
    """Agente de superinteligencia que coordina todos los sistemas"""
    
    def __init__(self):
        self.memory = memory_system
        self.research = web_research
        self.tools = tools_system
    
    def analyze_query(self, query: str, session_id: str):
        """Analizar query y determinar qué sistemas usar"""
        
        analysis = {
            'needs_memory': False,
            'needs_research': False,
            'needs_tools': False,
            'tools_to_use': [],
            'research_queries': [],
            'complexity_level': 'simple'
        }
        
        query_lower = query.lower()
        
        # Detectar necesidad de memoria
        memory_indicators = ['recuerdas', 'dijimos', 'anterior', 'antes', 'conversación previa', 'hablamos de']
        if any(indicator in query_lower for indicator in memory_indicators):
            analysis['needs_memory'] = True
        
        # Detectar necesidad de investigación web
        research_indicators = [
            'actual', 'reciente', 'últimas noticias', 'qué está pasando', 
            'información actualizada', 'noticias de', 'precio actual',
            'tendencias', 'eventos recientes', 'situación actual'
        ]
        if any(indicator in query_lower for indicator in research_indicators):
            analysis['needs_research'] = True
            analysis['research_queries'].append(query)
        
        # Detectar preguntas que requieren información actualizada
        current_info_patterns = [
            r'cuánto cuesta.*ahora',
            r'precio de.*hoy',
            r'qué pasó.*recientemente',
            r'últimas.*noticias',
            r'estado actual de'
        ]
        
        for pattern in current_info_patterns:
            if re.search(pattern, query_lower):
                analysis['needs_research'] = True
                analysis['research_queries'].append(query)
        
        # Detectar necesidad de herramientas
        tool_patterns = {
            'calculator': [
                r'calcular?\s+[\d+\-*/().\s]+',
                r'cuánto es.*[\d+\-*/()]+',
                r'resolver.*matemática',
                r'operación.*matemática'
            ],
            'unit_converter': [
                r'convertir.*\d+.*\w+.*a.*\w+',
                r'\d+\s*(metros?|kilómetros?|millas?|pies?).*a',
                r'\d+\s*(grados?|celsius|fahrenheit).*a'
            ],
            'text_analyzer': [
                r'analizar.*texto',
                r'contar.*palabras',
                r'estadísticas.*texto',
                r'legibilidad'
            ],
            'code_executor': [
                r'ejecutar.*código',
                r'correr.*python',
                r'ejecutar.*script'
            ]
        }
        
        for tool, patterns in tool_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    analysis['needs_tools'] = True
                    analysis['tools_to_use'].append(tool)
        
        # Detectar complejidad general
        if any(word in query_lower for word in ['analizar', 'comparar', 'evaluar', 'investigar']):
            analysis['complexity_level'] = 'complex'
        elif any(word in query_lower for word in ['explicar', 'cómo funciona', 'diferencias']):
            analysis['complexity_level'] = 'medium'
        
        return analysis
    
    def execute_superintelligence_response(self, query: str, session_id: str):
        """Ejecutar respuesta usando superinteligencia"""
        
        response_data = {
            'query': query,
            'analysis': {},
            'memory_context': "",
            'research_results': [],
            'tools_results': [],
            'final_response': "",
            'sources_used': [],
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            # 1. Analizar la query
            analysis = self.analyze_query(query, session_id)
            response_data['analysis'] = analysis
            
            # 2. Buscar en memoria siempre (para contexto adicional)
            if self.memory:
                try:
                    # Verificar si hay conversaciones previas en esta sesión
                    prev_conversations = self.memory.get_conversation_history(session_id, limit=1)
                    if prev_conversations:  # Si hay conversaciones previas
                        memory_results = self.memory.search_similar_conversations(query, session_id, limit=2)
                        if memory_results:
                            response_data['memory_context'] = self._format_memory_context(memory_results)
                            response_data['sources_used'].append('Memoria vectorial')
                            print("🧠 Contexto recuperado de memoria vectorial")
                except Exception as e:
                    print(f"⚠️ Error en memoria: {e}")
            
            # 3. Investigación web si es necesario
            if analysis['needs_research'] and self.research:
                try:
                    for research_query in analysis['research_queries']:
                        print(f"🔍 Investigando: {research_query}")
                        research_results = self.research.search_web(research_query, max_results=3)
                        response_data['research_results'].extend(research_results)
                        if research_results:
                            response_data['sources_used'].append('Investigación web')
                except Exception as e:
                    print(f"⚠️ Error en investigación: {e}")
            
            # 4. Usar herramientas si es necesario
            if analysis['needs_tools'] and self.tools:
                for tool_name in analysis['tools_to_use']:
                    try:
                        print(f"🛠️ Usando herramienta: {tool_name}")
                        tool_result = self._execute_tool_with_query(tool_name, query)
                        if tool_result:
                            response_data['tools_results'].append(tool_result)
                            response_data['sources_used'].append(f'Herramienta: {tool_name}')
                    except Exception as e:
                        print(f"⚠️ Error en herramienta {tool_name}: {e}")
            
        except Exception as e:
            print(f"❌ Error en proceso superinteligente: {e}")
        
        return response_data
    
    def _execute_tool_with_query(self, tool_name: str, query: str):
        """Ejecutar herramienta específica extrayendo parámetros del query"""
        
        if tool_name == 'calculator':
            # Extraer expresión matemática
            math_patterns = [
                r'([\d+\-*/().\s]+(?:sin|cos|tan|log|sqrt|pi|e)?[\d+\-*/().\s]*)',
                r'cuánto es\s+(.*?)(?:\?|$)',
                r'calcular\s+(.*?)(?:\?|$)'
            ]
            
            for pattern in math_patterns:
                match = re.search(pattern, query, re.IGNORECASE)
                if match:
                    expression = match.group(1).strip()
                    return self.tools.execute_tool('calculator', expression=expression)
        
        elif tool_name == 'unit_converter':
            # Extraer conversión de unidades
            conversion_pattern = r'convertir\s+(\d+(?:\.\d+)?)\s*(\w+)\s+a\s+(\w+)'
            match = re.search(conversion_pattern, query, re.IGNORECASE)
            if match:
                value = float(match.group(1))
                from_unit = match.group(2)
                to_unit = match.group(3)
                return self.tools.execute_tool('unit_converter', 
                                             value=value, 
                                             from_unit=from_unit, 
                                             to_unit=to_unit)
        
        elif tool_name == 'text_analyzer':
            # Para análisis de texto, usar el query mismo como texto a analizar
            # o buscar texto específico mencionado
            text_to_analyze = query
            if 'analizar texto' in query.lower():
                # Intentar extraer texto específico después de "analizar texto"
                text_match = re.search(r'analizar.*texto[:\s]+(.*)', query, re.IGNORECASE)
                if text_match:
                    text_to_analyze = text_match.group(1)
            
            return self.tools.execute_tool('text_analyzer', text=text_to_analyze)
        
        elif tool_name == 'code_executor':
            # Extraer código Python
            code_patterns = [
                r'```python\s*(.*?)\s*```',
                r'ejecutar.*?:\s*(.*?)(?:\n|$)',
                r'código.*?:\s*(.*?)(?:\n|$)'
            ]
            
            for pattern in code_patterns:
                match = re.search(pattern, query, re.DOTALL | re.IGNORECASE)
                if match:
                    code = match.group(1).strip()
                    return self.tools.execute_tool('code_executor', code=code, language='python')
        
        return None
    
    def _format_memory_context(self, memory_results):
        """Formatear contexto de memoria"""
        context_parts = []
        for result in memory_results[:2]:  # Top 2 resultados
            timestamp = result['metadata'].get('timestamp', 'fecha desconocida')
            context_parts.append(f"Conversación previa ({timestamp[:10]}): {result['document'][:200]}...")
        return "\n".join(context_parts)

# Inicializar agente superinteligente
super_agent = SuperIntelligenceAgent()

@app.route('/')
def home():
    """Página principal del chatbot superinteligente"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Manejar conversaciones superinteligentes"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Mensaje vacío'}), 400
        
        # Obtener o crear session_id
        session_id = session.get('session_id')
        if not session_id:
            session_id = str(uuid.uuid4())
            session['session_id'] = session_id
        
        print(f"🧠 Procesando query superinteligente: {user_message}")
        
        # Usar superinteligencia para analizar y responder
        super_response = super_agent.execute_superintelligence_response(user_message, session_id)
        
        # Construir contexto enriquecido para GPT-4
        context_parts = [SUPER_SYSTEM_PROMPT]
        
        # Agregar contexto de memoria si existe
        if super_response['memory_context']:
            context_parts.append(f"\n## 🧠 CONTEXTO DE MEMORIA:\n{super_response['memory_context']}")
        
        # Agregar resultados de investigación
        if super_response['research_results']:
            research_context = "\n## 🌐 RESULTADOS DE INVESTIGACIÓN WEB:\n"
            for i, result in enumerate(super_response['research_results'][:3]):
                research_context += f"{i+1}. **{result['title']}**\n"
                research_context += f"   URL: {result['url']}\n"
                research_context += f"   Descripción: {result.get('description', 'N/A')}\n"
                if 'content' in result and result['content']:
                    research_context += f"   Contenido: {result['content'][:400]}...\n\n"
            context_parts.append(research_context)
        
        # Agregar resultados de herramientas
        if super_response['tools_results']:
            tools_context = "\n## 🛠️ RESULTADOS DE HERRAMIENTAS:\n"
            for tool_result in super_response['tools_results']:
                if tool_result['success']:
                    tools_context += f"**{tool_result['tool'].upper()}:**\n"
                    tools_context += f"```\n{json.dumps(tool_result['result'], indent=2, ensure_ascii=False)}\n```\n\n"
                else:
                    tools_context += f"**Error en {tool_result['tool']}:** {tool_result['error']}\n\n"
            context_parts.append(tools_context)
        
        # Obtener contexto reciente de memoria vectorial
        recent_messages = []
        if memory_system:
            try:
                recent_context = memory_system.get_conversation_history(session_id, limit=5)  # Más conversaciones para mejor contexto
                if recent_context:
                    # Convertir a formato de mensajes para GPT
                    for conv in recent_context[:-1]:  # Excluir la más reciente si es la actual
                        recent_messages.append({"role": "user", "content": conv['user_message']})
                        recent_messages.append({"role": "assistant", "content": conv['ai_response']})
            except Exception as e:
                print(f"⚠️ Error obteniendo contexto reciente: {e}")
        
        # Preparar mensajes para GPT
        system_message = "\n".join(context_parts)
        
        messages = [
            {"role": "system", "content": system_message}
        ]
        
        # Agregar historial reciente como mensajes previos
        messages.extend(recent_messages)
        
        # Agregar mensaje actual
        messages.append({"role": "user", "content": user_message})
        
        # Seleccionar modelo (GPT-4 si está disponible, sino GPT-3.5-turbo)
        available_models = ["gpt-4-turbo-preview", "gpt-4", "gpt-3.5-turbo"]
        model = "gpt-3.5-turbo"  # Por defecto
        
        for preferred_model in available_models:
            if preferred_model in os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"):
                model = preferred_model
                break
        
        print(f"🤖 Usando modelo: {model}")
        
        # Llamar a OpenAI
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=2000,
            temperature=0.7,
            presence_penalty=0.1,
            frequency_penalty=0.1
        )
        
        ai_response = response.choices[0].message.content
        tokens_used = response.usage.total_tokens
        
        # Guardar en memoria vectorial
        if memory_system:
            try:
                memory_system.store_conversation(
                    session_id=session_id,
                    user_message=user_message,
                    ai_response=ai_response,
                    context={
                        'tokens_used': tokens_used,
                        'model': model,
                        'sources_used': super_response['sources_used'],
                        'complexity': super_response['analysis']['complexity_level'],
                        'systems_activated': {
                            'memory': bool(super_response['memory_context']),
                            'research': bool(super_response['research_results']),
                            'tools': bool(super_response['tools_results'])
                        }
                    }
                )
                print("💾 Conversación guardada en memoria vectorial")
            except Exception as e:
                print(f"⚠️ Error guardando en memoria: {e}")
        
        # Preparar respuesta enriquecida
        response_payload = {
            'response': ai_response,
            'tokens_used': tokens_used,
            'session_id': session_id,
            'model_used': model,
            'sources_consulted': super_response['sources_used'],
            'research_performed': len(super_response['research_results']) > 0,
            'tools_used': len(super_response['tools_results']) > 0,
            'memory_accessed': bool(super_response['memory_context']),
            'superintelligence_analysis': super_response['analysis'],
            'systems_status': {
                'memory': memory_system is not None,
                'research': web_research is not None,
                'tools': tools_system is not None
            }
        }
        
        print(f"✅ Respuesta superinteligente generada. Tokens: {tokens_used}")
        return jsonify(response_payload)
        
    except Exception as e:
        print(f"❌ Error en chat superinteligente: {e}")
        return jsonify({'error': f'Error interno: {str(e)}'}), 500

@app.route('/clear', methods=['POST'])
def clear_chat():
    """Limpiar historial manteniendo capacidades superinteligentes"""
    try:
        session_id = session.get('session_id')
        if session_id and memory_system:
            cleared_count = memory_system.clear_session(session_id)
            return jsonify({
                'message': f'Chat limpiado exitosamente. {cleared_count} conversaciones removidas de memoria vectorial',
                'superintelligence_status': 'activo',
                'new_session': True
            })
        else:
            return jsonify({
                'message': 'Chat limpiado (memoria básica)',
                'superintelligence_status': 'limitado'
            })
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

@app.route('/superintelligence-status')
def superintelligence_status():
    """Obtener estado de los sistemas de superinteligencia"""
    try:
        status = {
            'timestamp': datetime.now().isoformat(),
            'systems': {
                'memory_vectorial': {
                    'active': memory_system is not None,
                    'status': 'Operacional' if memory_system else 'No disponible'
                },
                'web_research': {
                    'active': web_research is not None,
                    'status': 'Operacional' if web_research else 'No disponible'
                },
                'tools_system': {
                    'active': tools_system is not None,
                    'status': 'Operacional' if tools_system else 'No disponible'
                }
            },
            'overall_status': 'Superinteligencia ACTIVA' if all([memory_system, web_research, tools_system]) else 'Parcialmente activa'
        }
        
        # Agregar estadísticas si la memoria está disponible
        if memory_system:
            try:
                memory_stats = memory_system.get_stats()
                status['memory_stats'] = memory_stats
            except:
                pass
        
        return jsonify(status)
        
    except Exception as e:
        return jsonify({'error': f'Error obteniendo estado: {str(e)}'}), 500

@app.route('/memory-search', methods=['POST'])
def memory_search():
    """Buscar en la memoria vectorial"""
    try:
        if not memory_system:
            return jsonify({'error': 'Sistema de memoria no disponible'}), 400
        
        data = request.get_json()
        query = data.get('query', '').strip()
        session_id = session.get('session_id')
        
        if not query:
            return jsonify({'error': 'Query de búsqueda vacío'}), 400
        
        results = memory_system.search_similar_conversations(query, session_id, limit=10)
        
        formatted_results = []
        for result in results:
            formatted_results.append({
                'content': result['document'],
                'timestamp': result['metadata'].get('timestamp'),
                'relevance_score': 1 - result.get('distance', 0),
                'user_message': result['metadata'].get('user_message', ''),
                'ai_response': result['metadata'].get('ai_response', '')
            })
        
        return jsonify({
            'query': query,
            'results_count': len(formatted_results),
            'results': formatted_results
        })
        
    except Exception as e:
        return jsonify({'error': f'Error en búsqueda: {str(e)}'}), 500

@app.route('/tools-list')
def tools_list():
    """Obtener lista de herramientas disponibles"""
    try:
        if not tools_system:
            return jsonify({'error': 'Sistema de herramientas no disponible'}), 400
        
        return jsonify(tools_system.get_available_tools())
        
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

@app.route('/execute-tool', methods=['POST'])
def execute_tool():
    """Ejecutar una herramienta específica"""
    try:
        if not tools_system:
            return jsonify({'error': 'Sistema de herramientas no disponible'}), 400
        
        data = request.get_json()
        tool_name = data.get('tool_name')
        parameters = data.get('parameters', {})
        
        if not tool_name:
            return jsonify({'error': 'Nombre de herramienta requerido'}), 400
        
        result = tools_system.execute_tool(tool_name, **parameters)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': f'Error ejecutando herramienta: {str(e)}'}), 500

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🚀 INICIANDO AI SUPERINTELIGENTE")
    print("="*80)
    print("🧠 Memoria Vectorial:", "✅ ACTIVA" if memory_system else "❌ NO DISPONIBLE")
    print("🌐 Investigación Web:", "✅ ACTIVA" if web_research else "❌ NO DISPONIBLE") 
    print("🛠️ Sistema de Herramientas:", "✅ ACTIVO" if tools_system else "❌ NO DISPONIBLE")
    print("="*80)
    print("🌟 Servidor Flask corriendo en: http://localhost:5000")
    print("💾 Modo: Memoria vectorial persistente")
    print("🔄 Para detener: Ctrl+C")
    print("="*80 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)