#!/usr/bin/env python3
"""
WebClone Pro - Herramienta profesional para clonado de sitios web
Versión: 2.1.0 - Corregida y Optimizada
"""

import requests
import os
import re
import json
import logging
import argparse
import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
from dataclasses import dataclass
import urllib3

# Desactivar warnings de SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

@dataclass
class CloneConfig:
    max_depth: int = 2
    max_workers: int = 3
    request_delay: float = 1.0
    timeout: int = 30
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    verify_ssl: bool = False
    download_assets: bool = True

class ProfessionalWebCloner:
    def __init__(self, base_url: str, output_dir: str = "./cloned_site", config: CloneConfig = None):
        self.base_url = base_url.rstrip('/')
        self.output_dir = Path(output_dir)
        self.config = config or CloneConfig()
        
        # Estado interno
        self.visited_urls = set()
        self.failed_urls = set()
        self.assets_downloaded = set()
        self.domain = urlparse(base_url).netloc
        
        # Crear directorio principal primero
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.session = self._create_session()
        self._setup_logging()
        self._create_output_structure()

    def _setup_logging(self):
        """Configura sistema de logging robusto"""
        log_file = self.output_dir / 'clone.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def _create_session(self) -> requests.Session:
        """Crea sesión HTTP configurada"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
        })
        
        if not self.config.verify_ssl:
            session.verify = False
            
        return session

    def _create_output_structure(self):
        """Crea estructura de directorios organizada"""
        directories = ['css', 'js', 'images', 'fonts', 'media', 'pages']
        for dir_name in directories:
            (self.output_dir / dir_name).mkdir(parents=True, exist_ok=True)

    def _get_url_hash(self, url: str) -> str:
        """Genera hash único para URL"""
        return hashlib.md5(url.encode('utf-8')).hexdigest()[:12]

    def _should_download(self, url: str, current_depth: int) -> bool:
        """Determina si se debe descargar la URL"""
        if current_depth > self.config.max_depth:
            return False
            
        parsed = urlparse(url)
        
        # Solo mismo dominio
        if parsed.netloc != self.domain:
            return False
            
        # Evitar tipos de archivo no deseados
        excluded_extensions = {'.pdf', '.zip', '.tar', '.gz', '.exe', '.dmg', '.doc', '.docx'}
        path_lower = parsed.path.lower()
        if any(path_lower.endswith(ext) for ext in excluded_extensions):
            return False
            
        # Evitar URLs comunes no necesarias
        excluded_paths = {'/cdn-cgi/', '/api/', '/admin/', '/logout', '/signout'}
        if any(excluded in path_lower for excluded in excluded_paths):
            return False
            
        return True

    def _download_resource(self, url: str, resource_type: str) -> str:
        """Descarga un recurso y retorna la ruta local"""
        if url in self.assets_downloaded:
            return ""
            
        try:
            self.logger.debug(f"Descargando recurso: {url}")
            response = self.session.get(url, timeout=self.config.timeout)
            response.raise_for_status()
            
            # Determinar extensión del archivo
            content_type = response.headers.get('content-type', '').lower()
            parsed_url = urlparse(url)
            original_ext = Path(parsed_url.path).suffix
            
            # Mapeo de extensiones por tipo de contenido
            ext_map = {
                'text/css': '.css',
                'application/javascript': '.js',
                'text/javascript': '.js',
                'image/jpeg': '.jpg',
                'image/jpg': '.jpg',
                'image/png': '.png',
                'image/gif': '.gif',
                'image/svg+xml': '.svg',
                'image/webp': '.webp',
                'font/woff': '.woff',
                'font/woff2': '.woff2',
                'application/font-woff': '.woff'
            }
            
            # Usar extensión del mapeo o de la URL
            extension = ext_map.get(content_type.split(';')[0], '')
            if not extension and original_ext:
                extension = original_ext
            elif not extension:
                extension = '.bin'
            
            # Generar nombre de archivo seguro
            filename = f"{self._get_url_hash(url)}{extension}"
            local_path = self.output_dir / resource_type / filename
            
            # Guardar archivo
            with open(local_path, 'wb') as f:
                f.write(response.content)
            
            self.assets_downloaded.add(url)
            self.logger.info(f"✅ Recurso descargado: {resource_type}/{filename}")
            
            return f"{resource_type}/{filename}"
            
        except Exception as e:
            self.logger.warning(f"⚠️ Error descargando recurso {url}: {e}")
            self.failed_urls.add(url)
            return ""

    def _process_css_content(self, css_content: str, base_url: str) -> str:
        """Procesa CSS y descarga recursos referenciados"""
        def replace_url(match):
            url_content = match.group(1).strip('"\'').strip()
            if not url_content or url_content.startswith(('data:', '#')):
                return match.group(0)
                
            full_url = urljoin(base_url, url_content)
            local_path = self._download_resource(full_url, 'images')
            
            if local_path:
                return f'url("{local_path}")'
            else:
                return match.group(0)
        
        # Reemplazar URLs en CSS
        url_pattern = r'url\([\'"]?([^\'\"\)]+)[\'"]?\)'
        processed_css = re.sub(url_pattern, replace_url, css_content)
        
        return processed_css

    def _process_html_content(self, html: str, base_url: str) -> str:
        """Procesa HTML y actualiza referencias a recursos locales"""
        soup = BeautifulSoup(html, 'lxml')
        
        # Procesar enlaces CSS
        for link in soup.find_all('link', rel='stylesheet'):
            css_url = link.get('href')
            if css_url:
                full_css_url = urljoin(base_url, css_url)
                local_path = self._download_resource(full_css_url, 'css')
                if local_path:
                    link['href'] = local_path
                    
                    # Procesar el CSS descargado
                    css_file_path = self.output_dir / local_path
                    if css_file_path.exists():
                        try:
                            with open(css_file_path, 'r', encoding='utf-8') as f:
                                css_content = f.read()
                            
                            processed_css = self._process_css_content(css_content, full_css_url)
                            
                            with open(css_file_path, 'w', encoding='utf-8') as f:
                                f.write(processed_css)
                        except Exception as e:
                            self.logger.warning(f"Error procesando CSS {local_path}: {e}")
        
        # Procesar imágenes
        for img in soup.find_all('img'):
            for attr in ['src', 'data-src', 'data-original']:
                img_url = img.get(attr)
                if img_url:
                    full_img_url = urljoin(base_url, img_url)
                    local_path = self._download_resource(full_img_url, 'images')
                    if local_path:
                        img[attr] = local_path
                    break
        
        # Procesar scripts JavaScript
        for script in soup.find_all('script'):
            script_url = script.get('src')
            if script_url:
                full_script_url = urljoin(base_url, script_url)
                local_path = self._download_resource(full_script_url, 'js')
                if local_path:
                    script['src'] = local_path
        
        # Procesar elementos con estilos en línea
        for tag in soup.find_all(style=True):
            style_content = tag['style']
            url_pattern = r'url\([\'"]?([^\'\"\)]+)[\'"]?\)'
            
            def replace_style_url(match):
                url_content = match.group(1).strip('"\'').strip()
                if not url_content or url_content.startswith(('data:', '#')):
                    return match.group(0)
                    
                full_url = urljoin(base_url, url_content)
                local_path = self._download_resource(full_url, 'images')
                
                if local_path:
                    return f'url("{local_path}")'
                else:
                    return match.group(0)
            
            new_style = re.sub(url_pattern, replace_style_url, style_content)
            tag['style'] = new_style
        
        # Procesar meta tags y links
        for meta in soup.find_all('meta', content=True):
            content = meta['content']
            if content.startswith(('http://', 'https://')):
                parsed_content = urlparse(content)
                if parsed_content.netloc == self.domain:
                    local_path = self._download_resource(content, 'images')
                    if local_path:
                        meta['content'] = local_path
        
        return str(soup)

    def clone_page(self, url: str, depth: int = 0) -> dict:
        """Clona una página individual y sus recursos"""
        normalized_url = url.rstrip('/')
        
        if not self._should_download(normalized_url, depth) or normalized_url in self.visited_urls:
            return {'status': 'skipped', 'url': normalized_url}
        
        self.visited_urls.add(normalized_url)
        self.logger.info(f"🌐 Clonando página (profundidad {depth}): {normalized_url}")
        
        try:
            # Rate limiting
            time.sleep(self.config.request_delay)
            
            response = self.session.get(normalized_url, timeout=self.config.timeout)
            response.raise_for_status()
            
            # Verificar que sea HTML
            content_type = response.headers.get('content-type', '').lower()
            if 'text/html' not in content_type:
                return {'status': 'not_html', 'url': normalized_url}
            
            # Procesar contenido HTML
            processed_html = self._process_html_content(response.text, normalized_url)
            
            # Guardar HTML procesado
            url_hash = self._get_url_hash(normalized_url)
            html_filename = f"page_{url_hash}.html"
            html_path = self.output_dir / 'pages' / html_filename
            
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(processed_html)
            
            # Extraer enlaces para clonado recursivo
            soup = BeautifulSoup(processed_html, 'lxml')
            links_to_clone = []
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                if href and not href.startswith(('javascript:', 'mailto:', 'tel:', '#')):
                    full_url = urljoin(normalized_url, href)
                    full_url_normalized = full_url.rstrip('/')
                    
                    if (self._should_download(full_url_normalized, depth + 1) and 
                        full_url_normalized not in self.visited_urls):
                        links_to_clone.append(full_url_normalized)
            
            result = {
                'status': 'success',
                'url': normalized_url,
                'local_path': str(html_path),
                'links_found': len(links_to_clone),
                'size': len(processed_html)
            }
            
            self.logger.info(f"✅ Página clonada exitosamente: {html_filename}")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Error clonando {normalized_url}: {e}")
            self.failed_urls.add(normalized_url)
            return {'status': 'error', 'url': normalized_url, 'error': str(e)}

    def generate_report(self):
        """Genera reporte detallado del clonado"""
        report = {
            'clone_session': {
                'base_url': self.base_url,
                'output_directory': str(self.output_dir),
                'config': {
                    'max_depth': self.config.max_depth,
                    'max_workers': self.config.max_workers,
                    'verify_ssl': self.config.verify_ssl
                }
            },
            'statistics': {
                'pages_cloned': len([f for f in (self.output_dir / 'pages').glob('*.html')]),
                'assets_downloaded': len(self.assets_downloaded),
                'total_files': sum(len(list((self.output_dir / d).glob('*'))) for d in ['css', 'js', 'images', 'fonts', 'media', 'pages']),
                'failed_urls': len(self.failed_urls)
            },
            'file_breakdown': {
                'html_pages': len(list((self.output_dir / 'pages').glob('*.html'))),
                'css_files': len(list((self.output_dir / 'css').glob('*'))),
                'js_files': len(list((self.output_dir / 'js').glob('*'))),
                'images': len(list((self.output_dir / 'images').glob('*'))),
                'fonts': len(list((self.output_dir / 'fonts').glob('*'))),
                'media': len(list((self.output_dir / 'media').glob('*')))
            }
        }
        
        # Guardar reporte JSON
        report_path = self.output_dir / 'clone_report.json'
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # Generar reporte legible
        readable_report = f"""
╔══════════════════════════════════════╗
║           WEB CLONE PRO - REPORT     ║
╚══════════════════════════════════════╝

📊 ESTADÍSTICAS DEL CLONADO:
──────────────────────────────────────
• URL Base: {report['clone_session']['base_url']}
• Directorio: {report['clone_session']['output_directory']}

📈 RESULTADOS:
──────────────────────────────────────
• Páginas HTML: {report['file_breakdown']['html_pages']}
• Archivos CSS: {report['file_breakdown']['css_files']}
• Archivos JS: {report['file_breakdown']['js_files']}
• Imágenes: {report['file_breakdown']['images']}
• Fuentes: {report['file_breakdown']['fonts']}
• URLs fallidas: {report['statistics']['failed_urls']}

📁 ESTRUCTURA COMPLETA:
──────────────────────────────────────
• Total de archivos: {report['statistics']['total_files']}

📍 Los archivos HTML están en: /pages/
📍 Los recursos están organizados por tipo

⏰ FECHA: {time.strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        print(readable_report)
        
        # Guardar reporte legible
        with open(self.output_dir / 'report.txt', 'w', encoding='utf-8') as f:
            f.write(readable_report)

    def run(self):
        """Ejecuta el proceso completo de clonado"""
        self.logger.info(f"🚀 Iniciando clonado profesional de: {self.base_url}")
        self.logger.info(f"📁 Directorio de salida: {self.output_dir}")
        
        start_time = time.time()
        
        try:
            # Usar ThreadPoolExecutor para paralelismo controlado
            with ThreadPoolExecutor(max_workers=self.config.max_workers) as executor:
                # Iniciar con la URL base
                future_to_url = {executor.submit(self.clone_page, self.base_url, 0): self.base_url}
                completed_pages = 0
                
                while future_to_url:
                    # Esperar por la siguiente tarea completada
                    done_future = next(as_completed(future_to_url))
                    url = future_to_url[done_future]
                    
                    try:
                        result = done_future.result()
                        completed_pages += 1
                        
                        if result['status'] == 'success':
                            self.logger.info(f"✅ Completada {completed_pages}: {url}")
                            
                            # Si tenemos profundidad disponible, procesar enlaces
                            if 'links_found' in result and result['links_found'] > 0:
                                current_depth = 1  # Profundidad para enlaces encontrados
                                if current_depth < self.config.max_depth:
                                    # Leer el HTML guardado para extraer enlaces
                                    try:
                                        with open(result['local_path'], 'r', encoding='utf-8') as f:
                                            soup = BeautifulSoup(f.read(), 'lxml')
                                        
                                        for link in soup.find_all('a', href=True):
                                            href = link['href']
                                            if href and not href.startswith(('javascript:', 'mailto:', 'tel:', '#')):
                                                full_url = urljoin(url, href).rstrip('/')
                                                
                                                if (self._should_download(full_url, current_depth) and 
                                                    full_url not in self.visited_urls and
                                                    full_url not in future_to_url):
                                                    future_to_url[
                                                        executor.submit(self.clone_page, full_url, current_depth)
                                                    ] = full_url
                                    except Exception as e:
                                        self.logger.warning(f"Error procesando enlaces de {url}: {e}")
                    
                    except Exception as e:
                        self.logger.error(f"Error en futuro para {url}: {e}")
                    
                    finally:
                        del future_to_url[done_future]
        
        except KeyboardInterrupt:
            self.logger.info("⏹️ Clonado interrumpido por el usuario")
        except Exception as e:
            self.logger.error(f"❌ Error fatal en el clonado: {e}")
        finally:
            elapsed_time = time.time() - start_time
            self.logger.info(f"⏱️ Tiempo total de ejecución: {elapsed_time:.2f} segundos")
            self.generate_report()

def main():
    """Función principal con interfaz de línea de comandos"""
    parser = argparse.ArgumentParser(
        description='WebClone Pro - Herramienta profesional para clonado de sitios web',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('url', help='URL del sitio a clonar')
    parser.add_argument('-o', '--output', default='./cloned_site', 
                       help='Directorio de salida (por defecto: ./cloned_site)')
    parser.add_argument('-d', '--depth', type=int, default=2,
                       help='Profundidad máxima de clonado (por defecto: 2)')
    parser.add_argument('-w', '--workers', type=int, default=3,
                       help='Número de workers concurrentes (por defecto: 3)')
    parser.add_argument('--delay', type=float, default=1.0,
                       help='Delay entre requests en segundos (por defecto: 1.0)')
    
    args = parser.parse_args()
    
    # Validar URL
    if not args.url.startswith(('http://', 'https://')):
        print("❌ Error: La URL debe incluir http:// o https://")
        return
    
    # Configuración
    config = CloneConfig(
        max_depth=args.depth,
        max_workers=args.workers,
        request_delay=args.delay
    )
    
    # Crear y ejecutar clonador
    cloner = ProfessionalWebCloner(args.url, args.output, config)
    
    try:
        cloner.run()
    except KeyboardInterrupt:
        print("\n⏹️ Operación cancelada por el usuario")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()