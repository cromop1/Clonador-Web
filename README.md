# 🌐 WebClone Pro

**Herramienta Profesional para Clonado de Sitios Web**  
*Versión 2.1.0 - Clonado Inteligente y Eficiente*

---

## 📖 Tabla de Contenidos

- [Descripción](#-descripción)
- [Características](#-características)
- [Instalación](#-instalación)
- [Uso Rápido](#-uso-rápido)
- [Guía de Uso](#-guía-de-uso)
- [Ejemplos Prácticos](#-ejemplos-prácticos)
- [Estructura de Archivos](#-estructura-de-archivos)
- [Configuración Avanzada](#-configuración-avanzada)
- [Solución de Problemas](#-solución-de-problemas)
- [Consideraciones Legales](#-consideraciones-legales)
- [Contribución](#-contribución)
- [Licencia](#-licencia)

---

## 🚀 Descripción

**WebClone Pro** es una herramienta avanzada escrita en Python diseñada para clonar sitios web de manera profesional, eficiente y organizada. Permite descargar páginas HTML, hojas de estilo CSS, archivos JavaScript, imágenes y otros recursos, manteniendo la estructura original del sitio y actualizando todas las referencias internas.

### 🎯 Casos de Uso Legítimos

- ✅ **Backup de sitios web propios**
- ✅ **Desarrollo y testing offline**
- ✅ **Análisis de seguridad autorizado**
- ✅ **Preservación de contenido**
- ✅ **Estudios de arquitectura web**

---

## ✨ Características

### 🔧 **Técnicas**
- **Clonado Multi-hilo** - Descargas concurrentes optimizadas
- **Procesamiento Inteligente** - Detección y actualización automática de recursos
- **Manejo de Recursos** - CSS, JS, imágenes, fuentes y medios
- **Rate Limiting** - Configurable para ser respetuoso con servidores
- **SSL Flexible** - Soporte para sitios con certificados auto-firmados

### 📊 **Profesional**
- **Logging Completo** - Seguimiento detallado de la ejecución
- **Reportes Automáticos** - Estadísticas en JSON y formato legible
- **Estructura Organizada** - Archivos categorizados por tipo
- **Manejo Robust de Errores** - Continuación ante fallos individuales

### 🛡️ **Seguridad**
- **User-Agent Personalizable** - Identificación transparente
- **Validación de Dominio** - Control de scope de clonado
- **Configuración Segura** - Opciones por defecto conservadoras

---

## 🛠️ Instalación

### Prerrequisitos

- **Python 3.8** o superior
- **pip** (gestor de paquetes de Python)

### Paso a Paso

1. **Clona o descarga el repositorio:**
   ```bash
   git clone https://github.com/tuusuario/webclone-pro.git
   cd webclone-pro
   ```

2. **Instala las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verifica la instalación:**
   ```bash
   python webclone_pro.py --help
   ```

### 📦 Dependencias

El archivo `requirements.txt` incluye:

```txt
requests>=2.28.0
beautifulsoup4>=4.11.0
lxml>=4.9.0
urllib3>=1.26.0
```

---

## 🎯 Uso Rápido

### Ejemplo Básico
```bash
python webclone_pro.py https://ejemplo.com
```

### Ejemplo con Opciones
```bash
python webclone_pro.py https://ejemplo.com -o ./mi_clon -d 3 -w 5 --delay 0.5
```

---

## 📖 Guía de Uso

### Sintaxis Completa

```bash
python webclone_pro.py URL [OPCIONES]
```

### Parámetros Principales

| Parámetro | Descripción | Por Defecto |
|-----------|-------------|-------------|
| `URL` | **Requerido** - URL del sitio a clonar | - |
| `-o, --output` | Directorio de salida | `./cloned_site` |
| `-d, --depth` | Profundidad máxima de clonado | `2` |
| `-w, --workers` | Número de workers concurrentes | `3` |
| `--delay` | Delay entre requests (segundos) | `1.0` |

### Opciones Avanzadas

| Opción | Efecto |
|--------|--------|
| `--verify-ssl` | Habilita verificación SSL |
| `--no-assets` | Solo descarga HTML (sin recursos) |

---

## 💡 Ejemplos Prácticos

### 1. **Clonado Básico de Sitio Personal**
```bash
python webclone_pro.py https://mi-blog-personal.com
```

### 2. **Clonado Profundo para Análisis**
```bash
python webclone_pro.py https://sitio-de-prueba.com -d 5 -w 10 -o ./analisis_completo
```

### 3. **Clonado Rápido con Múltiples Workers**
```bash
python webclone_pro.py https://portal-corporativo.com --delay 0.2 -w 8
```

### 4. **Backup de Sitio Propio con Estructura Específica**
```bash
python webclone_pro.py https://mi-empresa.com -o ./backup_$(date +%Y%m%d)
```

---

## 📁 Estructura de Archivos

### Salida Generada

```
cloned_site/
├── 📄 pages/               # Archivos HTML clonados
│   ├── page_a1b2c3d4e5f6.html
│   └── page_1234567890ab.html
├── 🎨 css/                 # Hojas de estilo
│   ├── bootstrap.min.css
│   └── estilos-personalizados.css
├── ⚡ js/                  # Archivos JavaScript
│   ├── jquery.min.js
│   └── app.js
├── 🖼️ images/             # Imágenes y gráficos
│   ├── logo.png
│   └── background.jpg
├── 🔤 fonts/              # Fuentes web
│   └── webfont.woff2
├── 📊 media/              # Otros recursos multimedia
├── 📋 clone.log           # Log detallado de ejecución
├── 📈 clone_report.json   # Reporte técnico (JSON)
└── 📄 report.txt          # Reporte legible
```

### Estructura de Reportes

**JSON Report** (`clone_report.json`):
```json
{
  "statistics": {
    "pages_cloned": 15,
    "assets_downloaded": 47,
    "total_files": 62,
    "failed_urls": 2
  },
  "file_breakdown": {
    "html_pages": 15,
    "css_files": 8,
    "js_files": 12,
    "images": 24,
    "fonts": 3
  }
}
```

---

## ⚙️ Configuración Avanzada

### Modificación de Configuración por Código

Puedes personalizar el comportamiento modificando la clase `CloneConfig`:

```python
config = CloneConfig(
    max_depth=5,           # Profundidad máxima
    max_workers=10,        # Workers concurrentes
    request_delay=0.5,     # Delay entre requests
    timeout=30,            # Timeout por request
    user_agent="Mi-Agent/1.0",  # User-Agent personalizado
    verify_ssl=False,      # Verificación SSL
    download_assets=True   # Descargar recursos
)
```

### Variables de Entorno (Opcional)

```bash
export WEB_CLONE_DELAY=0.5
export WEB_CLONE_WORKERS=5
python script.py https://ejemplo.com
```

---

## 🐛 Solución de Problemas

### Problemas Comunes y Soluciones

| Problema | Causa | Solución |
|----------|-------|----------|
| **SSL Certificate Error** | Certificado inválido | Usar `--no-ssl` o configurar `verify_ssl=False` |
| **Timeout en descargas** | Servidor lento o sobrecargado | Aumentar `timeout` en configuración |
| **Archivos corruptos** | Conexión intermitente | Reintentar con `--delay` mayor |
| **Falta de permisos** | Directorio sin acceso | Ejecutar como admin o cambiar directorio |

### Códigos de Error Comunes

| Código | Significado | Acción |
|--------|-------------|--------|
| `ERR_CONNECTION_TIMEOUT` | Timeout de conexión | Aumentar timeout/delay |
| `ERR_SSL_PROTOCOL_ERROR` | Error SSL | Deshabilitar verificación SSL |
| `ERR_ACCESS_DENIED` | Permisos insuficientes | Cambiar directorio de salida |

### Modo Debug

Para troubleshooting detallado, modifica el nivel de logging:

```python
logging.basicConfig(level=logging.DEBUG)
```

---

## ⚖️ Consideraciones Legales

### 🚫 **USO PROHIBIDO**

- ❌ Phishing o suplantación de identidad
- ❌ Clonado no autorizado de sitios web
- ❌ Violación de términos de servicio
- ❌ Infracción de derechos de autor
- ❌ Actividades maliciosas o fraudulentas

### ✅ **USO PERMITIDO**

- ✅ Sitios web de tu propiedad
- ✅ Con permiso explícito del propietario
- ✅ Para desarrollo y testing legítimo
- ✅ Backup y preservación autorizada
- ✅ Auditorías de seguridad consentidas

### 📜 Responsabilidad

**El usuario es el único responsable** del uso que dé a esta herramienta. Los desarrolladores no se hacen responsables por uso indebido o actividades ilegales.

---

## 🤝 Contribución

### ¿Cómo Contribuir?

1. **Fork** el proyecto
2. Crea una **rama** para tu feature (`git checkout -b feature/AmazingFeature`)
3. **Commit** tus cambios (`git commit -m 'Add AmazingFeature'`)
4. **Push** a la rama (`git push origin feature/AmazingFeature`)
5. Abre un **Pull Request**

### Guía de Desarrollo

- Sigue el estilo de código existente
- Incluye documentación para nuevas features
- Añade tests para nuevas funcionalidades
- Mantén la compatibilidad con versiones anteriores

### Reportar Issues

Si encuentras un bug o tienes una sugerencia:
1. Verifica que no exista ya reportado
2. Proporciona información detallada
3. Incluye logs y pasos para reproducir

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

---

## 🏆 Créditos

**WebClone Pro** - Versión 2.1.0  
Desarrollado con ❤️ para la comunidad de desarrollo y seguridad

### Mantenido por:
- **Equipo de Desarrollo** - [TrapStar]

### Agradecimientos:
- **Requests** - Por la excelente librería HTTP
- **Beautiful Soup** - Por el parsing HTML robusto
- **Contribuidores** - Por mejorar continuamente la herramienta


---

**⭐ ¿Te gusta este proyecto? Dale una estrella en GitHub!**

--- 
