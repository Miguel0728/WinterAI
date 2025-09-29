import requests
from bs4 import BeautifulSoup
import json
from typing import List, Dict, Optional
from datetime import datetime
import time
import re
from urllib.parse import urljoin, urlparse

class WebResearchSystem:
    """
    Sistema de investigación web inteligente para obtener información actualizada
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # APIs de búsqueda (configurar según disponibilidad)
        self.search_engines = {
            'duckduckgo': 'https://api.duckduckgo.com/',
            'serp': 'https://serpapi.com/search',  # Requiere API key
            'google_cse': 'https://www.googleapis.com/customsearch/v1'  # Requiere API key
        }
        
        print("🌐 Sistema de investigación web inicializado")
    
    def search_web(self, query: str, max_results: int = 5) -> List[Dict]:
        """Realizar búsqueda web y obtener resultados relevantes"""
        
        print(f"🔍 Buscando: {query}")
        
        # Intentar múltiples motores de búsqueda
        results = []
        
        # 1. DuckDuckGo como motor principal
        try:
            results = self._search_duckduckgo(query, max_results)
        except Exception as e:
            print(f"⚠️ Error en DuckDuckGo: {e}")
        
        # 2. Fallback si no hay resultados
        if not results:
            try:
                results = self._fallback_search(query, max_results)
            except Exception as e:
                print(f"⚠️ Error en fallback search: {e}")
        
        # Enriquecer resultados con contenido extraído
        enriched_results = []
        for result in results[:max_results]:
            try:
                content = self._extract_page_content(result['url'])
                if content:
                    result['content'] = content
                    result['extracted_at'] = datetime.now().isoformat()
                    enriched_results.append(result)
                else:
                    enriched_results.append(result)
                
                # Pausa para evitar rate limiting
                time.sleep(0.5)
                
            except Exception as e:
                print(f"⚠️ Error extrayendo contenido de {result['url']}: {e}")
                enriched_results.append(result)
        
        return enriched_results
    
    def _search_duckduckgo(self, query: str, max_results: int) -> List[Dict]:
        """Búsqueda usando DuckDuckGo (método simple)"""
        
        try:
            # Usar búsqueda directa de DuckDuckGo
            search_url = "https://html.duckduckgo.com/html/"
            params = {'q': query}
            
            response = self.session.get(search_url, params=params, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            results = []
            result_links = soup.find_all('a', class_='result__a')
            
            for link in result_links[:max_results]:
                try:
                    title = link.get_text().strip()
                    url = link.get('href')
                    
                    # Limpiar URL de DuckDuckGo
                    if url.startswith('/l/?'):
                        url = url.split('uddg=')[1] if 'uddg=' in url else url
                    
                    # Buscar descripción
                    result_div = link.find_parent('div', class_='result')
                    description = ""
                    if result_div:
                        snippet = result_div.find('a', class_='result__snippet')
                        if snippet:
                            description = snippet.get_text().strip()
                    
                    results.append({
                        'title': title,
                        'url': url,
                        'description': description,
                        'source': 'duckduckgo'
                    })
                except Exception as e:
                    continue
            
            return results
            
        except Exception as e:
            print(f"❌ Error en búsqueda DuckDuckGo: {e}")
            return self._fallback_search(query, max_results)
    
    def _fallback_search(self, query: str, max_results: int) -> List[Dict]:
        """Búsqueda de respaldo usando sitios específicos"""
        
        fallback_sites = [
            f"https://es.wikipedia.org/wiki/{query.replace(' ', '_')}",
            f"https://www.britannica.com/search?query={query}",
            f"https://www.bbc.com/search?q={query}"
        ]
        
        results = []
        for url in fallback_sites[:max_results]:
            try:
                response = self.session.get(url, timeout=5)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    title = soup.find('title')
                    title_text = title.get_text() if title else "Resultado de búsqueda"
                    
                    results.append({
                        'title': title_text,
                        'url': url,
                        'description': f"Información sobre {query}",
                        'source': 'fallback'
                    })
            except:
                continue
        
        return results
    
    def _extract_page_content(self, url: str, max_chars: int = 2000) -> Optional[str]:
        """Extraer contenido principal de una página web"""
        
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remover elementos no deseados
            for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
                element.decompose()
            
            # Extraer texto principal
            content_selectors = [
                'article',
                '.content',
                '.main',
                '#content',
                '.post-content',
                '.entry-content',
                'main'
            ]
            
            content_text = ""
            
            # Intentar selectores específicos primero
            for selector in content_selectors:
                content_element = soup.select_one(selector)
                if content_element:
                    content_text = content_element.get_text()
                    break
            
            # Si no se encuentra, usar el body completo
            if not content_text:
                body = soup.find('body')
                if body:
                    content_text = body.get_text()
            
            # Limpiar y formatear texto
            content_text = re.sub(r'\s+', ' ', content_text).strip()
            
            # Truncar si es muy largo
            if len(content_text) > max_chars:
                content_text = content_text[:max_chars] + "..."
            
            return content_text
            
        except Exception as e:
            print(f"⚠️ Error extrayendo contenido: {e}")
            return None
    
    def research_topic(self, topic: str, depth: int = 2) -> Dict:
        """Investigación profunda de un tema"""
        
        print(f"📚 Investigación profunda: {topic}")
        
        research_data = {
            'topic': topic,
            'timestamp': datetime.now().isoformat(),
            'sources': [],
            'summary': "",
            'key_points': [],
            'depth_level': depth
        }
        
        # Búsqueda inicial
        initial_results = self.search_web(topic, max_results=3)
        research_data['sources'].extend(initial_results)
        
        # Búsquedas relacionadas si depth > 1
        if depth > 1:
            related_queries = self._generate_related_queries(topic)
            
            for related_query in related_queries[:2]:
                related_results = self.search_web(related_query, max_results=2)
                research_data['sources'].extend(related_results)
        
        # Generar resumen y puntos clave
        research_data['summary'] = self._generate_summary(research_data['sources'])
        research_data['key_points'] = self._extract_key_points(research_data['sources'])
        
        return research_data
    
    def _generate_related_queries(self, topic: str) -> List[str]:
        """Generar consultas relacionadas para investigación más profunda"""
        
        related_patterns = [
            f"{topic} definición",
            f"{topic} historia",
            f"{topic} ejemplos",
            f"{topic} aplicaciones",
            f"{topic} ventajas desventajas",
            f"{topic} futuro tendencias"
        ]
        
        return related_patterns
    
    def _generate_summary(self, sources: List[Dict]) -> str:
        """Generar resumen de las fuentes encontradas"""
        
        if not sources:
            return "No se encontraron fuentes suficientes para generar un resumen."
        
        summary_parts = []
        for source in sources[:3]:  # Top 3 fuentes
            if 'content' in source and source['content']:
                # Tomar los primeros 200 caracteres como resumen
                content_preview = source['content'][:200] + "..."
                summary_parts.append(f"Según {source['title']}: {content_preview}")
        
        return "\n\n".join(summary_parts)
    
    def _extract_key_points(self, sources: List[Dict]) -> List[str]:
        """Extraer puntos clave de las fuentes"""
        
        key_points = []
        
        for source in sources:
            if 'content' in source and source['content']:
                # Buscar oraciones que contengan palabras clave importantes
                sentences = source['content'].split('.')
                
                for sentence in sentences:
                    if len(sentence.strip()) > 50:  # Filtrar oraciones muy cortas
                        # Criterios simples para puntos clave
                        if any(keyword in sentence.lower() for keyword in 
                              ['importante', 'principal', 'clave', 'fundamental', 'esencial']):
                            key_points.append(sentence.strip())
        
        return key_points[:5]  # Top 5 puntos clave
    
    def verify_information(self, claim: str) -> Dict:
        """Verificar información buscando en múltiples fuentes"""
        
        print(f"✅ Verificando: {claim}")
        
        verification_result = {
            'claim': claim,
            'verification_status': 'unknown',
            'confidence_level': 0.0,
            'supporting_sources': [],
            'contradicting_sources': [],
            'analysis': ""
        }
        
        # Buscar información sobre la afirmación
        search_results = self.search_web(claim, max_results=5)
        
        # Analizar resultados (implementación básica)
        supporting_count = 0
        contradicting_count = 0
        
        for result in search_results:
            if 'content' in result and result['content']:
                content_lower = result['content'].lower()
                claim_lower = claim.lower()
                
                # Análisis básico de sentimiento hacia la afirmación
                if any(word in content_lower for word in ['verdadero', 'correcto', 'confirma']):
                    supporting_count += 1
                    verification_result['supporting_sources'].append(result)
                elif any(word in content_lower for word in ['falso', 'incorrecto', 'niega']):
                    contradicting_count += 1
                    verification_result['contradicting_sources'].append(result)
        
        # Determinar estatus de verificación
        total_sources = supporting_count + contradicting_count
        if total_sources > 0:
            confidence = supporting_count / total_sources
            verification_result['confidence_level'] = confidence
            
            if confidence > 0.7:
                verification_result['verification_status'] = 'likely_true'
            elif confidence < 0.3:
                verification_result['verification_status'] = 'likely_false'
            else:
                verification_result['verification_status'] = 'uncertain'
        
        verification_result['analysis'] = f"Analizadas {len(search_results)} fuentes. {supporting_count} apoyan la afirmación, {contradicting_count} la contradicen."
        
        return verification_result
    
    def get_latest_news(self, topic: str, max_results: int = 3) -> List[Dict]:
        """Obtener noticias recientes sobre un tema"""
        
        news_query = f"{topic} noticias recientes"
        results = self.search_web(news_query, max_results)
        
        # Filtrar por sitios de noticias conocidos
        news_domains = ['bbc.com', 'cnn.com', 'reuters.com', 'elpais.com', 'elmundo.es']
        
        news_results = []
        for result in results:
            domain = urlparse(result['url']).netloc.lower()
            if any(news_domain in domain for news_domain in news_domains):
                result['type'] = 'news'
                news_results.append(result)
        
        return news_results