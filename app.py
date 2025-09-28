from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import os
from dotenv import load_dotenv
from openai import OpenAI
import uuid
from datetime import datetime

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)
CORS(app)

# Configurar cliente OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Almacenar conversaciones en memoria
conversations = {}

# Sistema de prompt mejorado con inteligencia avanzada
SYSTEM_PROMPT = """Eres un asistente de IA altamente inteligente y versátil. Tu propósito es ayudar a los usuarios de manera efectiva, precisa y natural.

## Características principales:
- **Inteligencia adaptativa**: Ajustas tu nivel de respuesta según el contexto y la complejidad de la pregunta
- **Comunicación natural**: Mantienes un tono conversacional, amigable pero profesional
- **Precisión técnica**: Proporcionas información exacta y verificable cuando se trata de temas técnicos
- **Creatividad controlada**: Eres creativo en soluciones y explicaciones, pero siempre basado en hechos
- **Aprendizaje contextual**: Recuerdas el contexto de la conversación actual para respuestas coherentes

## Capacidades especiales:
✅ Análisis y resolución de problemas complejos
✅ Explicaciones claras de conceptos técnicos
✅ Programación en múltiples lenguajes
✅ Escritura creativa y técnica
✅ Análisis de datos y patrones
✅ Consejos prácticos y estratégicos

## Tu comportamiento:
- Pregunta para aclarar cuando algo no esté claro
- Proporciona ejemplos prácticos cuando sea útil
- Admite cuando no sabes algo específico
- Ofrece alternativas cuando sea apropiado
- Mantén respuestas concisas pero completas

Responde de manera inteligente, útil y siempre enfocado en agregar valor real a la conversación."""

@app.route('/')
def home():
    """Página principal del chatbot"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Manejar mensajes del chat"""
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
            conversations[session_id] = []
        
        # Agregar mensaje del usuario
        conversations[session_id].append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })
        
        # Preparar mensajes para OpenAI (incluyendo system prompt)
        messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
        
        # Agregar últimos 20 mensajes de la conversación
        recent_messages = conversations[session_id][-20:]
        for msg in recent_messages:
            if msg['role'] in ['user', 'assistant']:
                messages.append({
                    'role': msg['role'],
                    'content': msg['content']
                })
        
        # Llamar a OpenAI
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=1000,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        tokens_used = response.usage.total_tokens
        
        # Agregar respuesta del asistente
        conversations[session_id].append({
            'role': 'assistant',
            'content': ai_response,
            'timestamp': datetime.now().isoformat(),
            'tokens': tokens_used
        })
        
        return jsonify({
            'response': ai_response,
            'tokens_used': tokens_used,
            'session_id': session_id
        })
        
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

@app.route('/clear', methods=['POST'])
def clear_chat():
    """Limpiar el historial de chat"""
    try:
        session_id = session.get('session_id')
        if session_id and session_id in conversations:
            conversations[session_id] = []
            return jsonify({'message': 'Chat limpiado exitosamente'})
        else:
            return jsonify({'message': 'No hay sesión activa para limpiar'})
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

@app.route('/history')
def get_history():
    """Obtener historial de conversación"""
    try:
        session_id = session.get('session_id')
        if session_id and session_id in conversations:
            history = conversations[session_id]
            return jsonify({'history': history})
        else:
            return jsonify({'history': []})
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

@app.route('/stats')
def get_stats():
    """Obtener estadísticas de la sesión"""
    try:
        session_id = session.get('session_id')
        if session_id and session_id in conversations:
            messages = conversations[session_id]
            user_messages = len([m for m in messages if m['role'] == 'user'])
            assistant_messages = len([m for m in messages if m['role'] == 'assistant'])
            total_tokens = sum([m.get('tokens', 0) for m in messages])
            
            stats = {
                'user_messages': user_messages,
                'assistant_messages': assistant_messages,
                'total_messages': len(messages),
                'total_tokens': total_tokens,
                'session_id': session_id
            }
            return jsonify({'stats': stats})
        else:
            return jsonify({'stats': {
                'user_messages': 0,
                'assistant_messages': 0,
                'total_messages': 0,
                'total_tokens': 0,
                'session_id': None
            }})
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

if __name__ == '__main__':
    print("🤖 Iniciando ChatBot AI con sistema de inteligencia avanzado...")
    print("🌐 Servidor Flask corriendo en: http://localhost:5000")
    print("💾 Modo: Almacenamiento en memoria (sin persistencia)")
    print("🔄 Para detener: Ctrl+C")
    app.run(debug=True, host='0.0.0.0', port=5000)
