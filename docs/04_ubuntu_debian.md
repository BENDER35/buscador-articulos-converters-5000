# Guía 4: Utilización de Ubuntu y Todo lo que Hay que Saber (Incluye Debian)

## 4.1 Introducción a Ubuntu y Debian

**Ubuntu** es una de las distribuciones Linux más populares, basada en **Debian**. Ambas comparten la misma filosofía de software libre y una estructura de paquetes similar (APT), pero con diferencias clave en su ciclo de lanzamiento, enfoque y filosofía.

- **Debian:** La "abuela" de Ubuntu. Es la distribución base sobre la que se construyen muchas otras. Conocida por su estabilidad, adherencia a los estándares y ciclo de lanzamiento más pausado.
- **Ubuntu:** Se lanza con una frecuencia cada 6 meses (versiones normales) cada 2 años (versiones LTS - Long Term Support). Ubuntu toma el código de Debian inestable y lo adapta, añadiendo sus propios repositorios y herramientas.

## 4.2 Instalación de Ubuntu

### 4.1.1 Requisitos mínimos
- Procesador: 2 GHz (recomendado 2+ GHz)
- Memoria RAM: 4 GB (mínimo 2 GB para versión ligera)
- Espacio en disco: 25 GB (SSD recomendado)
- Tarjeta gráfica: Cualquier tarjeta compatible con drivers open source

### 4.1.2 Descarga e instalación
1. Descargar la ISO desde: <https://ubuntu.com/download>
2. Grabar en USB:
   ```bash
   # Método Rufus (Windows) o balenaEtcher (Linux/Mac)
   # O desde Linux con dd:
   sudo dd if=ubuntu-24.04-desktop-amd64.iso of=/dev/sdX bs=1M status=progress
   ```
3. Arrancar desde USB (F12, F2 o Del).
4. Seguir el asistente de instalación:
   - Idioma: Español
   - Distribución del teclado: Español
   - Conexión Wi-Fi/Ethernet
   - Tipo de instalación: "Borrar disco e instalar Ubuntu" o "Instalar junto a Windows" (dual boot).

### 4.1.3 Particionado recomendado
- `/` (root): 20 GB sistema de archivos ext4
- `swap`: Igual a la RAM o 4-8 GB si hibernación
- `/home`: Resto del disco para documentos y configuraciones

## 4.2 Gestión de Paquetes (APT)

Ambas distribuciones usan **APT** (Advanced Package Tool) para gestionar software.

### 4.2.1 Comandos básicos
```bash
# Actualizar lista de paquetes
sudo apt update

# Actualizar todos los paquetes instalados
sudo apt full-upgrade

# Instalar un paquete
sudo apt install nombre-paquete

# Buscar un paquete
apt search nombre-busqueda

# Eliminar un paquete (mantener archivos de configuración)
sudo apt remove nombre-paquete

# Eliminar paquete y configuraciones
sudo apt purge nombre-paquete

# Buscar qué paquete contiene un comando
apt-cache search comando

# Ver historial de instalaciones
grep " install " /var/log/apt/history.log
```

### 4.2.2 Fuentes de software
Los repositorios principales vienen definidos en `/etc/apt/sources.list`. En Ubuntu/Debian typical:

```bash
# Ubuntu 24.04 LTS (Noble Numbat)
deb http://es.archive.ubuntu.com/ubuntu/ noble main restricted universe multiverse
deb http://es.archive.ubuntu.com/ubuntu/ noble-updates main restricted universe multiverse
deb http://security.ubuntu.com/ubuntu/ noble-security main restricted universe multiverse

# Debian 12 (Bookworm)
deb http://deb.debian.org/debian/ bookworm main contrib non-free non-free-firmware
deb http://deb.debian.org/debian/ bookworm-updates main contrib non-free non-free-firmware
deb http://security.debian.org/debian/ bookworm-security main contrib non-free non-free-firmware
```

### 4.2.3 Añadir repositorios adicionales
- **PPA (Personal Package Archives):** `sudo add-apt-repository ppa:usuario/ppa`
- **Backports:** Versiones más nuevas de software desde testing/unstable sin cambiar a "sid".
- **Flatpak/Snap:** Alternativas para software que no está en los repositorios oficiales.

## 4.3 Entorno de Escritorio (GUI)

### 4.3.1 Sabores (Ediciones) de Ubuntu
- **Ubuntu Desktop:** GNOME (experiencia moderna, similar a Windows/macOS).
- **Ubuntu MATE:** Entorno MATE, ligero y clásico.
- **Ubuntu Budgie:** Entorno Budgie, moderno pero ligero.
- **Ubuntu Server:** Sin interfaz gráfica por defecto (línea de comandos).

### 4.3.2 Cambiar de entorno
```bash
# Instalar otro escritorio (ej. KDE Plasma)
sudo apt install kde-plasma-desktop

# Seleccionar sesión al iniciar (pulsar nombre de usuario)
# O desinstalar:
sudo apt remove --autoremove kde-plasma-desktop
```

## 4.4 Configuración y Personalización

### 4.4.1 Actualizar el sistema regularmente
```bash
# Automatizar actualizaciones (Ubuntu)
sudo apt install unattended-upgrades
sudo dpkg-reconfigure --priority=low unattended-upgrades

# Verificar si hay actualizaciones pendientes
update-manager -c
```

### 4.4.2 Control de actualizaciones del kernel
Ubuntu conserva varios kernels anteriores por seguridad. Para limpiar:
```bash
# Ver kernels instalados
dpkg --list 'linux-image-*'

# Eliminar kernel antiguo (ej. el penúltimo)
sudo apt remove linux-image-5.15.0-XX-generic
```

### 4.4.3 Drivers propietarios
```bash
# Verificar drivers disponibles
ubuntu-drivers devices

# Instalar drivers recomendados
sudo ubuntu-drivers autoinstall
```

## 4.5 Debian: Diferencias y Consejos

### 4.5.1 ¿Cuándo usar Debian en lugar de Ubuntu?
- Servidores que requieren máxima estabilidad.
- Equipos antiguos con hardware limitado.
- Usuarios que prefieren un sistema "purista" sin capas de Ubuntu encima.
- Desarrollo que requiere comportamientos más predecibles de Debian.

### 4.5.2 Versiones de Debian
- **Stable:** La versión actual y probada (Debian 12 "Bookworm").
- **Testing:** Próxima versión estable (más actual que stable, menos inestable).
- **Unstable/Sid:** La versión más actual, puede tener errores.

### 4.5.3 Migración de Ubuntu a Debian
No existe un upgrade directo oficial, pero se puede seguir este procedimiento:
1. Copiar documentos importantes a `/home` o almacenamiento externo.
2. Realizar backup de configuraciones (`/etc`, `~/.config`).
3. Instalar Debian limpio y restaurar configuraciones y datos.

### 4.5.4 Comandos útiles en Debian
```bash
# Actualizar stable
sudo apt update && sudo apt full-upgrade

# Instalar firmware no-free (necesario para algunos hardware)
sudo apt install firmware-linux

# Backports (software más nuevo)
echo "deb http://deb.debian.org/debian bookworm-backports main" | sudo tee /etc/apt/sources.list.d/backports.list
sudo apt update
sudo apt install -t bookworm-backports nombre-paquete
```

## 4.6 Herramientas Esenciales para el Uso Diario

### 4.6.1 Ofimática
```bash
# LibreOffice (ofimática completa)
sudo apt install libreoffice

# Alternative ligera
sudo apt install abiword gnumeric
```

### 4.6.2 Navegadores
```bash
# Firefox (por defecto en Ubuntu)
sudo apt install firefox

# Chromium (versión open source de Chrome)
sudo apt install chromium-browser
```

### 4.6.3 Multimedia
```bash
# Codecs y reproductores
sudo apt install vlc

# Formatos restrictivos (paquetes "restricted")
sudo apt install ubuntu-restricted-extras
```

### 4.6.4 Herramientas de sistema
```bash
# Gestor de actualizaciones visual
sudo apt install update-manager

# Monitor de recursos
sudo apt install htop gtop

# Sistema de archivos
sudo apt install gparted (para particionado gráfico)
```

## 4.7 Consejos Avanzados

### 4.7.1 Sistema de archivos y permisos
- **root:** No trabajar como root constantemente. Usar `sudo` para tareas específicas.
- **sudoers:** Configurar permisos específicos en `/etc/sudoers` o archivos en `/etc/sudoers.d/`.
- **chmod/chown:** Gestionar permisos de archivos y carpetas.

### 4.7.2 Copias de seguridad
```bash
# Backup simple de carpeta personal
tar -czpvf backup-home-$(date +%Y%m%d).tar.gz /home/usuario

# Restore
tar -xzpf backup-home-*.tar.gz
```

### 4.7.3 Monitoreo de salud del sistema
```bash
# Espacio en disco
df -h

# Memoria usada
free -h

# Uso de CPU y procesos
htop

# Temperatura (si hay sensores)
sensors
```

### 4.7.4 Automatización de tareas
```bash
# Cron jobs para tareas programadas
crontab -e

# Ejecutar backup todos los días a las 2 AM
0 2 * * * tar -czpvf /home/backup-$(date +\%Y\%m\%d).tar.gz /home/usuario
```

## 4.8 Recursos y Comunidad
- **Foros Ubuntu:** <ubuntuforums.org> o <askubuntu.com>
- **Wiki Debian:** <wiki.debian.org>
- **Canales IRC/Matrix:** #ubuntu-es, #debian-es en irc.libera.chat
- **Reportar bugs:** <bugs.launchpad.net/ubuntu> o <bugs.debian.org>