// Elementos del DOM
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');
const loadingIndicator = document.getElementById('loadingIndicator');

// Estado de la aplicación mejorado
let isLoading = false;
let conversationHistory = [];
let sessionId = null;

// Función para formatear el tiempo
function formatTime(timestamp = null) {
    const date = timestamp ? new Date(timestamp) : new Date();
    return date.toLocaleTimeString('es-ES', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
}

// Función para formatear texto con markdown básico
function formatMarkdown(text) {
    // Escapar HTML primero
    const escaped = escapeHtml(text);
    
    // Aplicar formato markdown
    return escaped
        // Headers
        .replace(/^### (.*$)/gim, '<h3>$1</h3>')
        .replace(/^## (.*$)/gim, '<h2>$1</h2>')
        .replace(/^# (.*$)/gim, '<h1>$1</h1>')
        // Bold
        .replace(/\*\*\*(.+?)\*\*\*/g, '<strong><em>$1</em></strong>')
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        // Italic
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        .replace(/_(.+?)_/g, '<em>$1</em>')
        // Code blocks
        .replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
        .replace(/`(.+?)`/g, '<code>$1</code>')
        // Links
        .replace(/\[([^\]]+)\]\(([^\)]+)\)/g, '<a href="$2" target="_blank">$1</a>')
        // Line breaks
        .replace(/\n\n/g, '<br><br>')
        .replace(/\n/g, '<br>')
        // Lists
        .replace(/^\* (.+)$/gim, '<li>$1</li>')
        .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
}

// Función mejorada para crear un mensaje en el chat
function createMessage(text, isUser = false, timestamp = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
    
    const avatarSVG = isUser 
        ? `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
             <path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2M12 11a4 4 0 100-8 4 4 0 000 8z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
           </svg>`
        : `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
             <path d="M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
           </svg>`;
    
    const formattedContent = formatMarkdown(text);
    
    messageDiv.innerHTML = `
        <div class="message-avatar">
            ${avatarSVG}
        </div>
        <div class="message-content">
            <div class="message-bubble">
                <p class="message-text">${formattedContent}</p>
            </div>
            <span class="message-time">${formatTime(timestamp)}</span>
        </div>
    `;
    
    return messageDiv;
}

// Función para agregar mensaje al chat con animación
function addMessage(text, isUser = false, timestamp = null) {
    const messageElement = createMessage(text, isUser, timestamp);
    chatMessages.appendChild(messageElement);
    
    // Guardar en historial local
    conversationHistory.push({
        role: isUser ? 'user' : 'assistant',
        content: text,
        timestamp: timestamp || new Date().toISOString()
    });
    
    // Scroll suave al final
    requestAnimationFrame(() => {
        chatMessages.scrollTo({
            top: chatMessages.scrollHeight,
            behavior: 'smooth'
        });
    });
    
    return messageElement;
}

// Función mejorada para enviar mensaje
async function sendMessage() {
    const message = messageInput.value.trim();
    
    if (!message || isLoading) return;
    
    // Agregar mensaje del usuario
    addMessage(message, true);
    
    // Limpiar input
    messageInput.value = '';
    messageInput.style.height = 'auto';
    
    // Mostrar indicador de carga
    setLoading(true);
    
    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Pequeño delay para mejor UX
            await new Promise(resolve => setTimeout(resolve, 300));
            
            // Guardar session ID
            if (data.session_id) {
                sessionId = data.session_id;
            }
            
            // Agregar respuesta de la IA con efecto de escritura
            const botMessage = addMessage(data.response, false, data.timestamp);
            
            // Efecto de escritura (opcional)
            if (data.tokens_used) {
                console.log(`Tokens usados: ${data.tokens_used}`);
            }
            
        } else {
            addMessage(`❌ Error: ${data.error || 'Error desconocido'}`, false);
        }
    } catch (error) {
        console.error('Error:', error);
        addMessage('❌ Error de conexión. Por favor, intenta de nuevo.', false);
    } finally {
        setLoading(false);
    }
}

// Función para manejar el estado de carga
function setLoading(loading) {
    isLoading = loading;
    
    if (loading) {
        loadingIndicator.classList.add('show');
        sendBtn.disabled = true;
        messageInput.disabled = true;
    } else {
        loadingIndicator.classList.remove('show');
        sendBtn.disabled = false;
        messageInput.disabled = false;
        messageInput.focus();
    }
}

// Función mejorada para limpiar la conversación
async function clearConversation() {
    if (!confirm('¿Estás seguro de que quieres iniciar una nueva conversación?')) {
        return;
    }
    
    setLoading(true);
    
    try {
        const response = await fetch('/clear', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        if (response.ok) {
            // Limpiar mensajes del DOM
            chatMessages.innerHTML = '';
            conversationHistory = [];
            
            // Agregar mensaje de bienvenida
            addMessage('Hola, soy tu asistente AI. ¿En qué puedo ayudarte hoy?', false);
        } else {
            addMessage('❌ Error al limpiar la conversación.', false);
        }
    } catch (error) {
        console.error('Error al limpiar conversación:', error);
        addMessage('❌ Error de conexión al limpiar.', false);
    } finally {
        setLoading(false);
    }
}

// Event Listeners
sendBtn.addEventListener('click', sendMessage);
clearBtn.addEventListener('click', clearConversation);

// Enviar con Enter (sin Shift)
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Auto-resize del textarea (deshabilitado ya que usamos input)
messageInput.addEventListener('input', function() {
    // El input no necesita auto-resize, pero podríamos agregar validación
    const maxLength = 2000;
    if (this.value.length > maxLength) {
        this.value = this.value.substring(0, maxLength);
    }
});

// Funciones de utilidad
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Cargar historial previo (si existe)
async function loadHistory() {
    try {
        const response = await fetch('/history');
        const data = await response.json();
        
        if (data.history && data.history.length > 0) {
            conversationHistory = data.history;
            
            // Mostrar últimos mensajes
            data.history.slice(-10).forEach(msg => {
                if (msg.role !== 'system') {
                    addMessage(
                        msg.content, 
                        msg.role === 'user', 
                        msg.timestamp
                    );
                }
            });
        }
    } catch (error) {
        console.error('Error al cargar historial:', error);
    }
}

// Función para obtener estadísticas
async function getStats() {
    try {
        const response = await fetch('/stats');
        const data = await response.json();
        console.log('Estadísticas de la sesión:', data);
        return data;
    } catch (error) {
        console.error('Error al obtener estadísticas:', error);
    }
}

// Inicialización mejorada
document.addEventListener('DOMContentLoaded', () => {
    messageInput.focus();
    
    // Cargar historial previo
    // loadHistory(); // Descomenta si quieres cargar historial automáticamente
    
    // Establecer el tiempo en el mensaje de bienvenida
    const welcomeTime = document.querySelector('.message-time');
    if (welcomeTime) {
        welcomeTime.textContent = formatTime();
    }
    
    // Efecto de escritura para el mensaje de bienvenida
    const firstMessage = document.querySelector('.message-text');
    if (firstMessage && !firstMessage.dataset.animated) {
        firstMessage.dataset.animated = 'true';
        const text = firstMessage.textContent;
        firstMessage.textContent = '';
        let i = 0;
        const typeWriter = () => {
            if (i < text.length) {
                firstMessage.textContent += text.charAt(i);
                i++;
                setTimeout(typeWriter, 20);
            }
        };
        setTimeout(typeWriter, 300);
    }
});

// Manejar conectividad
window.addEventListener('online', () => {
    console.log('✅ Conexión restaurada');
});

window.addEventListener('offline', () => {
    console.log('⚠️ Conexión perdida');
    addMessage('⚠️ Sin conexión a internet. Los mensajes se enviarán cuando se restaure la conexión.', false);
});

// Detectar cuando el usuario está escribiendo
let typingTimeout;
messageInput.addEventListener('input', () => {
    clearTimeout(typingTimeout);
    
    // Aquí podrías enviar un evento al servidor indicando que el usuario está escribiendo
    typingTimeout = setTimeout(() => {
        // Usuario dejó de escribir
    }, 1000);
});

// Atajos de teclado
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + K para limpiar
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        clearConversation();
    }
    
    // Escape para cancelar/limpiar input
    if (e.key === 'Escape') {
        messageInput.value = '';
        messageInput.blur();
    }
});

// Prevenir pérdida de mensajes al cerrar
window.addEventListener('beforeunload', (e) => {
    if (messageInput.value.trim()) {
        e.preventDefault();
        e.returnValue = '¿Seguro que quieres salir? Tienes un mensaje sin enviar.';
    }
});

// Exportar funciones para uso global (debugging)
window.chatApp = {
    sendMessage,
    clearConversation,
    getStats,
    loadHistory,
    conversationHistory,
    sessionId
};