import os
import json
import numpy as np
from datetime import datetime
from typing import List, Dict, Optional
import hashlib
import sqlite3

class SuperMemorySystem:
    """
    Sistema de memoria vectorial avanzado para WinterAI
    Almacena y recupera conversaciones de manera inteligente
    """

    def __init__(self, db_path: str = "database/memory.db"):
        """Inicializar sistema de memoria"""
        self.db_path = db_path
        self._init_database()
        print("🧠 Sistema de memoria vectorial inicializado")

    def _init_database(self):
        """Crear tablas de base de datos si no existen"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    user_message TEXT NOT NULL,
                    ai_response TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    embedding TEXT,
                    metadata TEXT
                )
            ''')
            conn.execute('''
                CREATE INDEX IF NOT EXISTS idx_session_timestamp
                ON conversations(session_id, timestamp)
            ''')
            conn.commit()

    def _get_embedding(self, text: str) -> List[float]:
        """Generar embedding simple basado en hash (para demo)"""
        # En producción, usar embeddings reales como OpenAI o SentenceTransformers
        hash_obj = hashlib.md5(text.encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        np.random.seed(hash_int % 2**32)
        return np.random.normal(0, 1, 384).tolist()  # 384 dimensiones como SentenceTransformers

    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """Calcular similitud coseno"""
        a = np.array(a)
        b = np.array(b)
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    def store_conversation(self, session_id: str, user_message: str, ai_response: str, context: Dict = None):
        """Almacenar conversación en memoria"""
        if context is None:
            context = {}

        embedding = self._get_embedding(user_message)
        timestamp = datetime.now().isoformat()

        context.update({
            'timestamp': timestamp,
            'message_length': len(user_message),
            'response_length': len(ai_response)
        })

        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT INTO conversations (session_id, user_message, ai_response, timestamp, embedding, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                session_id,
                user_message,
                ai_response,
                timestamp,
                json.dumps(embedding),
                json.dumps(context)
            ))
            conn.commit()

    def search_similar_conversations(self, query: str, session_id: str = None, limit: int = 5) -> List[Dict]:
        """Buscar conversaciones similares"""
        query_embedding = self._get_embedding(query)

        with sqlite3.connect(self.db_path) as conn:
            # Obtener todas las conversaciones (en producción, usar índice vectorial)
            if session_id:
                cursor = conn.execute('''
                    SELECT id, session_id, user_message, ai_response, timestamp, embedding, metadata
                    FROM conversations
                    WHERE session_id = ?
                    ORDER BY timestamp DESC
                    LIMIT 100
                ''', (session_id,))
            else:
                cursor = conn.execute('''
                    SELECT id, session_id, user_message, ai_response, timestamp, embedding, metadata
                    FROM conversations
                    ORDER BY timestamp DESC
                    LIMIT 100
                ''')

            conversations = []
            for row in cursor.fetchall():
                conv_id, sess_id, user_msg, ai_resp, ts, emb_str, meta_str = row
                try:
                    embedding = json.loads(emb_str)
                    metadata = json.loads(meta_str)
                    similarity = self._cosine_similarity(query_embedding, embedding)

                    conversations.append({
                        'id': conv_id,
                        'session_id': sess_id,
                        'user_message': user_msg,
                        'ai_response': ai_resp,
                        'timestamp': ts,
                        'similarity': similarity,
                        'metadata': metadata,
                        'document': f"Usuario: {user_msg}\nAI: {ai_resp}"
                    })
                except:
                    continue

            # Ordenar por similitud y devolver top resultados
            conversations.sort(key=lambda x: x['similarity'], reverse=True)
            return conversations[:limit]

    def get_conversation_history(self, session_id: str, limit: int = 10) -> List[Dict]:
        """Obtener historial de conversación para una sesión"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT user_message, ai_response, timestamp, metadata
                FROM conversations
                WHERE session_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (session_id, limit))

            history = []
            for row in cursor.fetchall():
                user_msg, ai_resp, ts, meta_str = row
                metadata = json.loads(meta_str) if meta_str else {}
                history.append({
                    'user_message': user_msg,
                    'ai_response': ai_resp,
                    'timestamp': ts,
                    'metadata': metadata
                })

            return list(reversed(history))  # Más antiguo primero

    def clear_session_memory(self, session_id: str):
        """Limpiar memoria de una sesión específica"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('DELETE FROM conversations WHERE session_id = ?', (session_id,))
            conn.commit()

    def get_memory_stats(self) -> Dict:
        """Obtener estadísticas de memoria"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('SELECT COUNT(*), COUNT(DISTINCT session_id) FROM conversations')
            total_conversations, unique_sessions = cursor.fetchone()

            cursor = conn.execute('SELECT AVG(LENGTH(user_message) + LENGTH(ai_response)) FROM conversations')
            avg_length = cursor.fetchone()[0] or 0

            return {
                'total_conversations': total_conversations,
                'unique_sessions': unique_sessions,
                'average_message_length': round(avg_length, 2)
            }