# Guía 6: Linux para Principiantes (MD y PDF) - Entorno y Comandos Básicos

## 6.1 ¿Por qué aprender Linux?

Linux es un sistema operativo de código abierto que ofrece una alternativa segura, estable y libre a Windows y macOS. Es la base de la mayoría de servidores, servidores web, dispositivos móviles (Android) y supercomputadoras. Para principiantes, aprender Linux brinda:

- **Control total** sobre tu equipo.
- **Seguridad** inherente a su arquitectura.
- **Rendimiento** en hardware antiguo.
- **Conocimiento transferible** a servidores y empleo técnico.

## 6.2 Instalación Rápida

### Opción A: Dual boot con Windows
1. Descargar ISO de Ubuntu/Mint desde sus webs oficiales.
2. Crear USB bootable (Rufus en Windows, `dd` en Linux/Mac).
3. Arrancar desde USB (F12/F2/Del) y seguir el asistente de instalación.
4. Elegir "Instalar junto a Windows" o "Borrar disco" para Linux.

### Opción B: Máquina Virtual (más segura para probar)
```bash
# Usando VirtualBox (gratis)
1. Instalar VirtualBox y el "Extension Pack".
2. Crear nueva máquina virtual -> Selector ISO de Ubuntu.
3. Asignar 2-4 GB RAM y 20 GB disco virtual.
4. Iniciar y seguir el asistente de instalación dentro de la VM.
```

### Opción C: Termux (Android)
- Instalar Termux desde F-Droid.
- Usar comandos básicos de Linux en Android (limitado pero útil).

## 6.3 Entorno Gráfico (GUI) Básico

Al iniciar sesión, verás:

| Elemento | Descripción |
|----------|-------------|
| **Panel superior** | Menú de aplicaciones, fecha/hora, notificaciones. |
| **Panel inferior** | Lanzadores de aplicaciones, área de notificación. |
| **Escritorio** | Fondo donde se colocan ventanas y iconos. |
| **Menú de aplicaciones** | Ver todas las apps instaladas; búsqueda incluida. |
| **Explorador de archivos** | Nautilus (Ubuntu), Thunar (XFCE), Dolphin (KDE). Acceder con `Archivos` o el icono de carpeta. |

## 6.4 El Entorno de Línea de Comandos (CLI)

La forma más potente de interactuar con Linux es mediante la **Terminal** (o consola). Abrirla:

- ** Atajo de teclado:** `Ctrl + Alt + T` (la mayoría de distribuciones).
- **Menú:** Aplicaciones -> Accesorios -> Terminal.
- **Atajo rápido:** Clic derecho en el escritorio -> "Abrir en terminal".

### 6.4.1 Comandos Fundamentales

| Comando | Descripción | Ejemplo |
|---------|-------------|---------|
| `pwd` | Muestra la ruta actual donde te encuentras. | `pwd` → `/home/usuario` |
| `ls` | Lista archivos y carpetas. | `ls` (archivos actuales), `ls -l` (detallado), `ls -a` (incluye ocultos). |
| `cd` | Cambia de directorio. | `cd Documentos`, `cd ..` (retroceder), `cd` (home). |
| `mkdir` | Crea una nueva carpeta. | `mkdir nuevo_proyecto`. |
| `rmdir` | Elimina una carpeta vacía. | `rmdir carpeta_vacia`. |
| `rm` | Elimina archivos/ carpetas. | `rm archivo.txt`, `rm -r carpeta` (contenido). |
| `cp` | Copia archivos o carpetas. | `cp archivo.txt /backup/`, `cp -r carpeta1/ carpeta2/`. |
| `mv` | Mueve o renombra archivos. | `mv viejo.txt nuevo.txt`, `mv archivo /ruta/destino/`. |
| `touch` | Crea un archivo vacío o actualiza la fecha. | `touch nuevo_archivo.txt`. |
| `cat` | Muestra el contenido de un archivo. | `cat archivo.txt`. |
| `echo` | Imprime texto en pantalla. | `echo "Hola Mundo"`. |
| `clear` | Limpia la pantalla de la terminal. | `clear`. |
| `man` | Manual de consulta de cualquier comando. | `man ls` para ver ayuda de `ls`. |
| `--help` | Ayuda rápida de un comando. | `ls --help`. |

### 6.4.2 Navegación y Sistema de Archivos

```
Estructura jerárquica típica:
/
├── bin/        # Binarios del sistema
├── boot/       # Archivos de arranque
├── etc/        # Ficheros de configuración
├── home/       # Directorios de usuario (tus documentos)
│   └── usuario/ <-- aquí estás por defecto
├── lib/        # Bibliotecas del sistema
├── media/      # Dispositivos extraíbles (USB, CDs)
├── mnt/        # Montaje temporal de dispositivos
├── opt/        # Software adicional (opcional)
├── proc/       # Información del proceso del kernel
├── root/       # Directorio del usuario superusuario (root)
├── run/        # Información de tiempo de ejecución
├── sbin/       # Binarios para administración
├── selinux/    # Seguridad mejorada (NSA)
├── srv/        # Datos de servicios
├── tmp/        # Archivos temporales (se borran al reiniciar)
├── usr/        # Programas y datos de usuario compartidos
├── var/        # Archivos variables (logs, colas, etc.)
└── var/log/    # Registros del sistema (system.log, auth.log, etc.)
```

### 6.4.3 Permisos y Propietarios

Los archivos en Linux tienen permisos que controlan quién puede leer, escribir o ejecutarlos. Se representan en tres grupos:

| Símbolo | Significado | Números |
|---------|-------------|---------|
| `r` (read) | Lectura | 4 |
| `w` (write) | Escritura | 2 |
| `x` (execute) | Ejecución | 1 |
| - | Sin permiso | 0 |

#### Ver permisos: `ls -l`
```
-rw-r--r-- 1 usuario usuario 1234 May 10 10:00 archivo.txt
```
- Primeros 3 caracteres (`rw-`): Dueño (usuario).
- Siguientes 3 (`r--`): Grupo.
- Últimos 3 (`r--`): Otros (todo el mundo).

#### Cambiar permisos: `chmod`
```bash
# Ejemplo: dar lectura y escritura a todos
chmod 644 archivo.txt  # (6=4+2 dueño, 4 grupo, 4 otros)

# Solo dueño pueda leer y ejecutar
chmod 555 archivo.txt  # Solo lectura y ejecución para todos

# Dueño con lectura/escritura/ejecución, grupo y otros solo lectura
chmod 755 script.sh
```

#### Cambiar propietario: `chown`
```bash
# Cambiar dueño de un archivo
chown nuevo_usuario: nuevo_grupo archivo.txt

# Cambiar dueño recursivamente de una carpeta
chown -R usuario:grupo /ruta/directorio
```

### 6.4.4 Gestión de Procesos

#### Ver procesos en ejecución: `ps` y `top`
```bash
# Ver tus procesos actuales
ps aux

# Ver proceso en tiempo real (interactivo)
top

# Ver solo los procesos más consumidores de memoria/CPU
htop  (requiere instalación: sudo apt install htop)
```

#### Detener un proceso
```bash
# Identificar el PID (ID del proceso)
ps aux | grep nombre_proceso

# Matar (terminar) el proceso usando su PID
kill 1234          # Petición suave de terminación
kill -9 1234       # Fuerza la terminación (SIGKILL)
```

### 6.4.5 Redes Básicas

#### Ver tu dirección IP:
```bash
ip a          # Nueva sintaxis moderna
ifconfig      # Sintaxis antigua (puede no estar instalada)
```

#### Probar conexión:
```bash
ping google.com  # Verifica conectividad básica
```

#### Transferencia de archivos en red:
```bash
scp archivo.txt usuario@192.168.1.100:/ruta/destino/  # Secure Copy
sftp usuario@192.168.1.100                         # Secure FTP
```

### 6.4.6 Búsqueda y Filtrado

#### `find` - Buscar archivos:
```bash
# Buscar todos los .txt en el directorio actual y subdirectorios
find . -name "*.txt"

# Buscar por tamaño (mayor a 100MB)
find /home -size +100M

# Buscar por fecha de modificación (últimos 7 días)
find /home -mtime -7
```

#### `grep` - Buscar texto dentro de archivos:
```bash
# Buscar "error" en un archivo
grep "error" log.txt

# Búsqueda insensible a mayúsculas/minúsculas
grep -i "error" log.txt

# Mostrar número de línea donde aparece
grep -n "error" log.txt

# Invertir búsqueda (mostrar líneas que NO contienen)
grep -v "error" log.txt
```

### 6.4.7 Comodines y Expansiones

| Símbolo | Significado | Ejemplo |
|---------|-------------|---------|
| `*` | Cualquier cadena de caracteres | `ls *.pdf` (todos los PDFs) |
| `?` | Un solo carácter | `ls ?.txt` (archivo.txt, pero no archivo2.txt) |
| `[abc]` | Cualquier carácter dentro de corchetes | `ls [abc]*` (archivos que empiezan por a, b o c) |

## 6.5 Comandos Windows vs Linux (Equivalencias)

| Tarea en Windows | Comando/Linux Equivalente | Comentario |
|------------------|--------------------------|------------|
| `cd C:\Users` | `cd /home/usuario` | Cambiar al home directory |
| `dir` | `ls` | Listar archivos |
| `dir /s` | `find . -type f` | Buscar archivos recursivamente |
| `mkdir carpeta` | `mkdir carpeta` | Crear carpeta |
| `rm archivo.txt` | `rm archivo.txt` | Borrar archivo |
| `rm -r carpeta` | `rm -r carpeta` | Borrar carpeta |
| `copy archivo.txt destino` | `cp archivo.txt destino/` | Copiar archivo |
| `move archivo.txt nuevo.nombre` | `mv archivo.txt nuevo.nombre` | Mover o renombrar |
| `ipconfig` | `ip a` | Ver dirección IP |
| `ping www.google.com` | `ping google.com` | Probar red |
| `taskmanager` | `top` o `htop` | Ver procesos |
| `control panel` | `system-configuration` o configuración del sistema | Panel de control |
| `notepad` | `nano` o `gedit` | Editor de texto |
| `calc` | `galculator` o `bc` | Calculadora |
| `defragmentar` | `e4defrag` o `fstrim` | Defragmentación (sistemas de archivo diferentes) |
| `regedit` | `No equivalente directo` | El registro no existe en Linux (usar archivos de configuración en `/etc` y `~/`.). |

## 6.6 Historia de Algunos Comandos de Linux

### 6.6.1 `ls` (List)
- **Origen:** Comando original de Unix (década de 1970).
- **Nombre:** Viene de "list directory contents".
- **Evolution:** Ha evolucionado desde simples listados hasta incluir opciones como `-l`, `-a`, `-h` (human-readable sizes).
- **Dato curioso:** El comando `ls` fue uno de los primeros en implementar banderas cortas (-) vs largas (--), influyendo en casi todos los comandos Unix/Linux posteriores.

### 6.6.2 `cd` (Change Directory)
- **Origen:** Uno de los comandos más antiguos de Unix, presente en los shells más tempranos de la década de 1970.
- **Propósito:** Cambiar el directorio de trabajo actual.
- **Evolution:** Soporta rutas absolutas (`/home/usuario`) y relativas (`../`, `./`). El comando `cd` sin argumentos siempre regresa al directorio home del usuario.

### 6.6.3 `grep` (Global Regular Expression Print)
- **Origen:** Creado en 1973 por Ken Thompson para Unix.
- **Origen del nombre:** Se inspiró en el comando `ed` (line editor) donde `/g` significaba "global" y `p` "print". El comando original buscaba patrones en archivos: `grep "patrón" archivo`.
- **Dato curioso:** El nombre original era una referencia al comando de edición: `g/re/p` (global regex print). Siguió siendo uno de los comandos más utilizados en la historia de Unix por su potencia de búsqueda de texto.

### 6.6.4 `ps` (Process Status)
- **Origen:** Uno de los primeros comandos de gestión de procesos en Unix Version 1 (principios de 1970).
- **Función:** Muestra información sobre los procesos en ejecución.
- **Evolution:** Originalmente mostraba solo el PID y el comando. Con el tiempo añadió opciones para ver uso de CPU, memoria, propietario, etc. El `ps aux` (BSD) y `ps -ef` (System V) son variantes históricas que aún coexisten.

### 6.6.5 `cat` (Concatenation)
- **Origen:** Presentado en Unix Version 1 (1971).
- **Significado:** Originalmente significaba "concatenation" (concatenación), usado para unir múltiples archivos en uno solo.
- **Uso principal:** Mostrar contenido de un archivo por pantalla (`cat archivo`), aunque su propósito original era concatenar archivos: `cat archivo1 archivo2 > combined.txt`.
- **Dato curioso:** El nombre `cat` es uno de los comandos más cortos y memorables, y sigue siendo el comando estándar para ver archivos pequeños en todos los sistemas Unix/Linux.

### 6.6.6 `sudo` (Superuser DO)
- **Origen:** Agregado a Berkeley Unix (BSD) a principios de 1980s por Bob Fabbish.
- **Propósito:** Ejecutar comandos con privilegios de superusuario (root) sin necesidad de iniciar sesión como root.
- **Evolution:** Se convirtió en el estándar de facto en la mayoría de distribuciones Linux. Alternativas incluyen `doas` (OpenBSD, más simple y minimalista) y `polkit` (para interfaces gráficas).
- **Dato curioso:** La escritura de `sudo` en el log está auditada por defecto en casi todas las distribuciones, registrando qué comando ejecutó cada usuario y cuándo.

## 6.7 Recursos para Seguir Aprendiendo

### 7.1 Libros Recomendados (Grátis en línea)
- **"The Linux Command Line"** de William Shotts: <http://linuxcommand.org>
- **"Introduction to Linux"** de Machtelt Garrels: <http://tldp.org/LDP/intro-linux/html/)
- **"Linux Basics for Hackers"** de OccupyTheMidnight (enfocado en seguridad).

### 7.2 Práctica Diaria
1. Intentar realizar tareas cotidianas en la terminal en lugar de la interfaz gráfica.
2. Consultar `man` o `--help` antes de usar un comando nuevo.
3. Unir un comando nuevo cada día y usarlo durante 24 horas.
4. Unirse a comunidades: <r/linux4noobs> en Reddit, #linux-es en IRC/Matrix.

### 7.3 Distribuciones Recomendadas para Primeros Pasos
1. **Linux Mint:** Basada en Ubuntu, pero con menú de inicio tipo Windows y más "out-of-the-box".
2. **Zorin OS:** Interfaz muy parecida a Windows/macOS para facilitar la transición.
3. **Ubuntu:** La opción más populares con mayor documentación y soporte.
4. **Lubuntu/Xubuntu:** Versiones ligeras de Ubuntu para equipos antiguos.

## 7.8 Comandos de Supervivencia (Emergency)

Si algo va mal y no puedes acceder al sistema gráfico:

```bash
# Reiniciar el sistema gráfico (si está bloqueado)
Ctrl + Alt + F1   # Cambiar a terminal virtual TTY1
# Ingresar usuario y password, entonces:
sudo systemctl restart gdm3          # Debian/Ubuntu con GNOME
sudo systemctl restart lightdm       # Ubuntu con LXDE/XFCE
sudo systemctl restart sddm          # KDE Plasma

# Reparar gestor de arranque (GRUB)
sudo grub-mkconfig -o /boot/grub/grub.cfg
sudo update-grub

# Modo de recuperación (desde el menú de arranque)
# Seleccionar "Advanced options for Ubuntu" -> "Recovery mode"
# Luego elegir "root" shell para mantenimiento
```

## 7.9 Glosario Rápido

| Termino | Definición |
|---------|------------|
| **Shell** | Interprete de comandos (bash, zsh, fish). |
| **Kernel** | Núcleo del sistema operativo (gestiona hardware). |
| **Distro/Distribución** | Versión empaquetada de Linux (Ubuntu, Debian, etc.). |
| **Repositorio** | Lugar donde se almacenan programas y actualizaciones. |
| **PAQUETE** | Software instalable (.deb en Debian/Ubuntu, .rpm en Fedora/opensuse). |
| **DEPENDENCIAS** | Otros programas que necesita un software para funcionar. |
| **PPA** | Personal Package Archive (repositorios adicionales para Ubuntu). |
| **Flatpak/Snap** | Formatos de sandboxing/isolación de aplicaciones. |
| **Root** | Usuario superusuario con permisos de todo el sistema. |
| **Sudo** | Ejecutar comando como root temporalmente. |
| **FHS** | Filesystem Hierarchy Standard (estándar de estructura de carpetas). |
| **Terminal** | Interfaz de línea de comandos (CLI). |
| **GUI** | Interfaz Gráfica de Usuario (ventanas, iconos, ratón). |