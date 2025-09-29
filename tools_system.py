import math
import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import subprocess
import sys
import os

class ToolsSystem:
    """
    Sistema de herramientas básico para el AI superinteligente
    """
    
    def __init__(self):
        self.available_tools = {
            'calculator': self.calculator,
            'date_time': self.date_time_info,
            'text_analyzer': self.text_analyzer,
            'code_executor': self.safe_code_executor,
            'unit_converter': self.unit_converter,
            'json_formatter': self.json_formatter,
            'password_generator': self.password_generator,
            'url_analyzer': self.url_analyzer
        }
        
        print("🛠️ Sistema de herramientas básico inicializado")
    
    def execute_tool(self, tool_name: str, **kwargs) -> Dict:
        """Ejecutar una herramienta específica"""
        
        if tool_name not in self.available_tools:
            return {
                'success': False,
                'error': f"Herramienta '{tool_name}' no disponible",
                'available_tools': list(self.available_tools.keys())
            }
        
        try:
            result = self.available_tools[tool_name](**kwargs)
            return {
                'success': True,
                'tool': tool_name,
                'result': result,
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'success': False,
                'tool': tool_name,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def calculator(self, expression: str) -> Dict:
        """Calculadora avanzada con funciones matemáticas"""
        
        try:
            # Limpiar la expresión
            expression = expression.replace('^', '**')  # Convertir ^ a **
            
            # Funciones matemáticas permitidas
            allowed_functions = {
                'sin': math.sin,
                'cos': math.cos,
                'tan': math.tan,
                'log': math.log,
                'log10': math.log10,
                'sqrt': math.sqrt,
                'abs': abs,
                'pow': pow,
                'pi': math.pi,
                'e': math.e,
                'factorial': math.factorial,
                'ceil': math.ceil,
                'floor': math.floor
            }
            
            # Validar que solo contenga caracteres seguros
            safe_chars = set('0123456789+-*/().pielog sinctanqrfab ')
            if not all(c.lower() in safe_chars for c in expression):
                return {'error': 'Expresión contiene caracteres no permitidos'}
            
            # Evaluar la expresión
            result = eval(expression, {"__builtins__": {}}, allowed_functions)
            
            return {
                'expression': expression,
                'result': result,
                'type': type(result).__name__
            }
            
        except Exception as e:
            return {'error': f'Error en cálculo: {str(e)}'}
    
    def date_time_info(self, operation: str = 'current', **kwargs) -> Dict:
        """Información y operaciones con fechas y horas"""
        
        now = datetime.now()
        
        operations = {
            'current': lambda: {
                'current_datetime': now.isoformat(),
                'current_date': now.strftime('%Y-%m-%d'),
                'current_time': now.strftime('%H:%M:%S'),
                'day_of_week': now.strftime('%A'),
                'week_number': now.isocalendar()[1],
                'day_of_year': now.timetuple().tm_yday
            },
            
            'add_days': lambda days: {
                'original_date': now.isoformat(),
                'days_added': days,
                'result_date': (now + timedelta(days=days)).isoformat()
            },
            
            'time_difference': lambda date1, date2: {
                'date1': date1,
                'date2': date2,
                'difference_days': (datetime.fromisoformat(date2) - datetime.fromisoformat(date1)).days
            },
            
            'format_date': lambda date_str, format_str: {
                'original': date_str,
                'formatted': datetime.fromisoformat(date_str).strftime(format_str)
            }
        }
        
        if operation in operations:
            return operations[operation](**kwargs)
        else:
            return {'error': f'Operación {operation} no disponible'}
    
    def text_analyzer(self, text: str) -> Dict:
        """Analizador de texto avanzado"""
        
        # Estadísticas básicas
        word_count = len(text.split())
        char_count = len(text)
        char_count_no_spaces = len(text.replace(' ', ''))
        sentence_count = len([s for s in text.split('.') if s.strip()])
        paragraph_count = len([p for p in text.split('\n\n') if p.strip()])
        
        # Análisis de legibilidad (índice Flesch simplificado)
        avg_sentence_length = word_count / max(sentence_count, 1)
        avg_word_length = sum(len(word) for word in text.split()) / max(word_count, 1)
        
        # Palabras más frecuentes
        words = re.findall(r'\b\w+\b', text.lower())
        word_freq = {}
        for word in words:
            if len(word) > 3:  # Ignorar palabras muy cortas
                word_freq[word] = word_freq.get(word, 0) + 1
        
        top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Detección de idioma básica
        spanish_indicators = ['el', 'la', 'de', 'que', 'y', 'es', 'en', 'un', 'con', 'no']
        english_indicators = ['the', 'and', 'to', 'of', 'a', 'in', 'is', 'it', 'you', 'that']
        
        spanish_score = sum(1 for word in spanish_indicators if word in text.lower())
        english_score = sum(1 for word in english_indicators if word in text.lower())
        
        detected_language = 'español' if spanish_score > english_score else 'inglés'
        
        return {
            'statistics': {
                'word_count': word_count,
                'character_count': char_count,
                'character_count_no_spaces': char_count_no_spaces,
                'sentence_count': sentence_count,
                'paragraph_count': paragraph_count,
                'average_sentence_length': round(avg_sentence_length, 2),
                'average_word_length': round(avg_word_length, 2)
            },
            'readability': {
                'estimated_reading_time_minutes': round(word_count / 200, 1),
                'complexity_score': round((avg_sentence_length + avg_word_length) / 2, 2),
                'detected_language': detected_language
            },
            'top_words': top_words,
            'text_preview': text[:100] + '...' if len(text) > 100 else text
        }
    
    def safe_code_executor(self, code: str, language: str = 'python') -> Dict:
        """Ejecutor de código seguro (solo Python básico)"""
        
        if language.lower() != 'python':
            return {'error': 'Solo se soporta Python actualmente'}
        
        # Lista de imports y funciones prohibidas por seguridad
        forbidden_patterns = [
            'import os', 'import sys', 'import subprocess', 'import socket',
            'open(', 'file(', 'exec(', 'eval(', '__import__',
            'input(', 'raw_input(', 'compile(', 'globals()', 'locals()',
            'dir(', 'vars(', 'getattr(', 'setattr(', 'delattr('
        ]
        
        # Verificar código prohibido
        code_lower = code.lower()
        for pattern in forbidden_patterns:
            if pattern in code_lower:
                return {'error': f'Código contiene patrón prohibido: {pattern}'}
        
        # Límite de líneas
        if len(code.split('\n')) > 20:
            return {'error': 'Código demasiado largo (máximo 20 líneas)'}
        
        try:
            # Capturar salida
            import io
            import contextlib
            
            output_buffer = io.StringIO()
            
            # Namespace limitado
            safe_namespace = {
                'math': math,
                'print': lambda *args: output_buffer.write(' '.join(str(arg) for arg in args) + '\n'),
                '__builtins__': {
                    'len': len, 'str': str, 'int': int, 'float': float,
                    'list': list, 'dict': dict, 'tuple': tuple, 'set': set,
                    'range': range, 'enumerate': enumerate, 'zip': zip,
                    'sum': sum, 'max': max, 'min': min, 'abs': abs,
                    'round': round, 'sorted': sorted, 'reversed': reversed
                }
            }
            
            # Ejecutar código
            exec(code, safe_namespace)
            
            output = output_buffer.getvalue()
            
            return {
                'code': code,
                'output': output if output else 'Código ejecutado sin salida',
                'language': language,
                'status': 'success'
            }
            
        except Exception as e:
            return {
                'code': code,
                'error': str(e),
                'language': language,
                'status': 'error'
            }
    
    def unit_converter(self, value: float, from_unit: str, to_unit: str) -> Dict:
        """Conversor de unidades"""
        
        # Conversiones a metros (unidad base)
        length_units = {
            'mm': 0.001, 'cm': 0.01, 'm': 1, 'km': 1000,
            'in': 0.0254, 'ft': 0.3048, 'yd': 0.9144, 'mi': 1609.34
        }
        
        # Conversiones a gramos (unidad base)
        weight_units = {
            'mg': 0.001, 'g': 1, 'kg': 1000, 't': 1000000,
            'oz': 28.3495, 'lb': 453.592
        }
        
        # Conversiones a Celsius (unidad base)
        def temp_to_celsius(value, unit):
            if unit == 'c': return value
            elif unit == 'f': return (value - 32) * 5/9
            elif unit == 'k': return value - 273.15
            else: raise ValueError("Unidad de temperatura no válida")
        
        def temp_from_celsius(value, unit):
            if unit == 'c': return value
            elif unit == 'f': return value * 9/5 + 32
            elif unit == 'k': return value + 273.15
            else: raise ValueError("Unidad de temperatura no válida")
        
        try:
            from_unit = from_unit.lower()
            to_unit = to_unit.lower()
            
            # Conversión de longitud
            if from_unit in length_units and to_unit in length_units:
                meters = value * length_units[from_unit]
                result = meters / length_units[to_unit]
                category = 'length'
            
            # Conversión de peso
            elif from_unit in weight_units and to_unit in weight_units:
                grams = value * weight_units[from_unit]
                result = grams / weight_units[to_unit]
                category = 'weight'
            
            # Conversión de temperatura
            elif from_unit in ['c', 'f', 'k'] and to_unit in ['c', 'f', 'k']:
                celsius = temp_to_celsius(value, from_unit)
                result = temp_from_celsius(celsius, to_unit)
                category = 'temperature'
            
            else:
                return {'error': f'No se puede convertir de {from_unit} a {to_unit}'}
            
            return {
                'original_value': value,
                'original_unit': from_unit,
                'converted_value': round(result, 6),
                'converted_unit': to_unit,
                'category': category,
                'formula': f'{value} {from_unit} = {round(result, 6)} {to_unit}'
            }
            
        except Exception as e:
            return {'error': f'Error en conversión: {str(e)}'}
    
    def json_formatter(self, json_string: str, operation: str = 'format') -> Dict:
        """Formateador y validador de JSON"""
        
        try:
            # Intentar parsear el JSON
            parsed_json = json.loads(json_string)
            
            if operation == 'format':
                formatted = json.dumps(parsed_json, indent=2, ensure_ascii=False)
                return {
                    'valid': True,
                    'formatted': formatted,
                    'size': len(json_string),
                    'formatted_size': len(formatted)
                }
            
            elif operation == 'minify':
                minified = json.dumps(parsed_json, separators=(',', ':'))
                return {
                    'valid': True,
                    'minified': minified,
                    'original_size': len(json_string),
                    'minified_size': len(minified),
                    'compression_ratio': round((1 - len(minified)/len(json_string)) * 100, 2)
                }
            
            elif operation == 'analyze':
                def analyze_structure(obj, path="root"):
                    if isinstance(obj, dict):
                        return {
                            'type': 'object',
                            'keys': list(obj.keys()),
                            'key_count': len(obj),
                            'nested_objects': {k: analyze_structure(v, f"{path}.{k}") 
                                             for k, v in obj.items() if isinstance(v, (dict, list))}
                        }
                    elif isinstance(obj, list):
                        return {
                            'type': 'array',
                            'length': len(obj),
                            'item_types': list(set(type(item).__name__ for item in obj))
                        }
                    else:
                        return {'type': type(obj).__name__, 'value': str(obj)[:50]}
                
                analysis = analyze_structure(parsed_json)
                return {
                    'valid': True,
                    'structure_analysis': analysis,
                    'total_keys': len(str(parsed_json).split('"')) // 2,
                    'estimated_depth': str(parsed_json).count('{') + str(parsed_json).count('[')
                }
            
        except json.JSONDecodeError as e:
            return {
                'valid': False,
                'error': str(e),
                'error_line': getattr(e, 'lineno', 'unknown'),
                'error_column': getattr(e, 'colno', 'unknown')
            }
    
    def password_generator(self, length: int = 12, include_symbols: bool = True, 
                         include_numbers: bool = True, include_uppercase: bool = True) -> Dict:
        """Generador de contraseñas seguras"""
        
        import random
        import string
        
        if length < 4 or length > 100:
            return {'error': 'La longitud debe estar entre 4 y 100 caracteres'}
        
        chars = string.ascii_lowercase
        
        if include_uppercase:
            chars += string.ascii_uppercase
        if include_numbers:
            chars += string.digits
        if include_symbols:
            chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"
        
        password = ''.join(random.choice(chars) for _ in range(length))
        
        # Calcular fortaleza
        strength_score = 0
        if any(c.islower() for c in password): strength_score += 1
        if any(c.isupper() for c in password): strength_score += 1
        if any(c.isdigit() for c in password): strength_score += 1
        if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password): strength_score += 1
        if length >= 12: strength_score += 1
        if length >= 16: strength_score += 1
        
        strength_levels = ['Muy débil', 'Débil', 'Regular', 'Buena', 'Fuerte', 'Muy fuerte']
        strength = strength_levels[min(strength_score, 5)]
        
        return {
            'password': password,
            'length': length,
            'strength': strength,
            'strength_score': f'{strength_score}/6',
            'contains_lowercase': any(c.islower() for c in password),
            'contains_uppercase': any(c.isupper() for c in password),
            'contains_numbers': any(c.isdigit() for c in password),
            'contains_symbols': any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
        }
    
    def url_analyzer(self, url: str) -> Dict:
        """Analizador de URLs"""
        
        from urllib.parse import urlparse, parse_qs
        
        try:
            parsed = urlparse(url)
            
            analysis = {
                'original_url': url,
                'scheme': parsed.scheme,
                'domain': parsed.netloc,
                'path': parsed.path,
                'query_string': parsed.query,
                'fragment': parsed.fragment,
                'is_secure': parsed.scheme == 'https',
                'has_www': parsed.netloc.startswith('www.'),
                'path_segments': [seg for seg in parsed.path.split('/') if seg],
                'query_parameters': parse_qs(parsed.query) if parsed.query else {}
            }
            
            # Información adicional
            domain_parts = parsed.netloc.split('.')
            if len(domain_parts) >= 2:
                analysis['top_level_domain'] = domain_parts[-1]
                analysis['domain_name'] = domain_parts[-2] if len(domain_parts) >= 2 else ''
            
            # Detección de tipo de sitio (básico)
            domain_lower = parsed.netloc.lower()
            if any(social in domain_lower for social in ['facebook', 'twitter', 'instagram', 'linkedin']):
                analysis['site_type'] = 'social_media'
            elif any(shop in domain_lower for shop in ['amazon', 'ebay', 'shop', 'store']):
                analysis['site_type'] = 'ecommerce'
            elif any(news in domain_lower for news in ['bbc', 'cnn', 'news', 'times']):
                analysis['site_type'] = 'news'
            else:
                analysis['site_type'] = 'general'
            
            return analysis
            
        except Exception as e:
            return {'error': f'Error analizando URL: {str(e)}'}
    
    def get_available_tools(self) -> Dict:
        """Obtener lista de herramientas disponibles con descripciones"""
        
        return {
            'calculator': {
                'description': 'Calculadora matemática avanzada',
                'parameters': ['expression'],
                'example': 'sqrt(16) + sin(pi/2)'
            },
            'date_time': {
                'description': 'Operaciones con fechas y horas',
                'parameters': ['operation', 'kwargs'],
                'example': 'operation="add_days", days=30'
            },
            'text_analyzer': {
                'description': 'Análisis completo de texto',
                'parameters': ['text'],
                'example': 'Analizar este texto completo'
            },
            'code_executor': {
                'description': 'Ejecutor de código Python seguro',
                'parameters': ['code', 'language'],
                'example': 'print("Hola mundo")'
            },
            'unit_converter': {
                'description': 'Conversor de unidades',
                'parameters': ['value', 'from_unit', 'to_unit'],
                'example': 'value=100, from_unit="km", to_unit="mi"'
            },
            'json_formatter': {
                'description': 'Formateador y validador JSON',
                'parameters': ['json_string', 'operation'],
                'example': 'operation="format"'
            },
            'password_generator': {
                'description': 'Generador de contraseñas seguras',
                'parameters': ['length', 'include_symbols', 'include_numbers'],
                'example': 'length=16, include_symbols=True'
            },
            'url_analyzer': {
                'description': 'Analizador de URLs',
                'parameters': ['url'],
                'example': 'https://www.ejemplo.com/path?param=value'
            }
        }