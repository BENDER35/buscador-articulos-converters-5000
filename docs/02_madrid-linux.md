# Guía 2: Linux Oficial de la Comunidad de Madrid (madrid-linux)

## 2.1 ¿Qué es madrid-linux?

**madrid-linux** es la distribución oficial de software libre y GNU/Linux de la Comunidad de Madrid, basada en Debian y diseñada para ofrecer un entorno seguro, estable y adaptado a las necesidades de la administración pública y ciudadanos. Su objetivo es promover el uso de software libre en el entorno institucional y facilitar la migración de usuarios de entornos propietarios.

## 2.2 Características Principales

- **Base:** Debian Stable (actualmente basándose en Debian 12 "Bookworm").
- **Entorno de escritorio:** MATE (por su ligereza y estabilidad) y KDE Plasma (en versiones recientes).
- **Herramientas incluidas:** Ofimática (LibreOffice), navegadores web, cliente de correo, herramientas de desarrollo, y aplicaciones de productividad específicas para la administración.
- **Actualizaciones:** Seguimiento del ciclo de lanzamiento de Debian con añadidos de la Comunidad de Madrid.
- **Idioma:** Pre-configurado en español por defecto.
- **Accesibilidad:** Incluye herramientas de asistencias visuales y auditivas.

## 2.3 Descarga Oficial

### 2.3.1 Imagen ISO
- **URL oficial:** <https://www.madrid.org/madrid-linux>
- **Arquitecturas compatibles:** amd64 (64-bit), i386 (32-bit - en desuso).
- **Versiones disponibles:**
    - `madrid-linux-desktop-amd64.iso`
    - `madrid-linux-desktop-i386.iso`
    - `madrid-linux-server-amd64.iso` (para servidores)

### 2.3.2 Verificación de la ISO
- **Suma de verificación (SHA256):** Disponible en la misma página de descargas.
- **Comando de verificación:**
  ```bash
  sha256sum madrid-linux-desktop-amd64.iso
  ```
- **Firma GPG:** Las ISOs están firmadas con la clave pública de la Comunidad de Madrid. Se recomienda verificar la firma:
  ```bash
  gpg --verify madrid-linux-desktop-amd64.iso.sha256 madrid-linux-desktop-amd64.iso
  ```

### 2.3.3 Descargas Alternativas
- **Mirrors oficiales:** <https://mirrors.madrid.org/madrid-linux/>
- **Torrent:** Disponible para descargas grandes para reducir carga en los servidores principales.

## 2.4 Instalación Básica

1. Grabar la ISO en un USB utilizando Etcher, Rufus o `dd`:
   ```bash
   sudo dd if=madrid-linux-desktop-amd64.iso of=/dev/sdX bs=1M status=progress
   ```
2. Arrancar desde el USB (F12, F2 o Del durante el arranque).
3. Seguir el instalador gráfico:
    - Seleccionar idioma: Español.
    - Distribución del teclado: Español.
    - Conexión a red: Configurar Wi-Fi o Ethernet.
    - Usuario root: Crear cuenta de usuario con permisos de administrador.
4. Reiniciar tras completar la instalación.

## 2.5 Primeros Pasos tras la Instalación

- **Actualizar el sistema:**
  ```bash
  sudo apt update && sudo apt full-upgrade
  ```
- **Instalar codecs y multimedia (opcional):**
  ```bash
  sudo apt install lubuntu-restricted-extras
  ```
- **Configurar repositorios oficiales:**
  ```bash
  sudo nano /etc/apt/sources.list
  ```
  Añadir las líneas del mirror de madrid-linux si no están incluidas por defecto.

## 2.6 Recursos Adicionales
- **Documentación:** <https://docs.madrid.org/madrid-linux>
- **Foro de soporte:** <foro.madrid.org>
- **Twitter/Actualizaciones:** @madrid_linux