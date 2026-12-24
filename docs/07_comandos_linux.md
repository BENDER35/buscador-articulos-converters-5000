# Guía 7: Comandos de Linux para Principiantes, Equivalentes con Windows y Historia

## 7.1 Introducción a la Línea de Comandos

La línea de comandos (Terminal/CLI) es una de las habilidades más valiosas que puede aprender un usuario de informática. A diferencia de la interfaz gráfica (GUI), la terminal permite automatizar tareas, resolver problemas rápidamente y tener control total sobre el sistema.

En esta guía veremos:
1. Los comandos esenciales para empezar.
2. Sus equivalentes en el entorno de Windows (cmd y PowerShell).
3. La historia y contexto de los comandos más importantes.

## 7.2 Cuadrícula de Mandamientos: Comandes Esenciales

### 7.2.1 Navegación y Administración de Archivos

| Propósito | Comando Linux | Uso Básico | Equivalente Windows (cmd) | Equivalente Windows (PowerShell) |
|-----------|---------------|------------|---------------------------|----------------------------------|
| Ver directorio actual | `pwd` | Muestra la ruta completa | `cd` (sin argumentos muestra la ruta actual) | `Get-Location` |
| Listar archivos | `ls` | Lista contenido del directorio | `dir` | `Get-ChildItem` o `ls` (PowerShell acepta comandos Linux) |
| Listar con detalles | `ls -l` | Lista con permisos, dueño, fecha | `dir /q` | `Get-ChildItem -Property Name, Length, LastWriteTime` |
| Listar todos (incluidos ocultos) | `ls -a` | Incluye archivos que empiezan con `.` | `dir /a` | `Get-ChildItem -Force` |
| Cambiar de directorio | `cd` | `cd /ruta/o/nombre` | `cd ruta\o\nombre` | `Set-Location -Path "ruta\o\nombre"` |
| Subir un nivel | `cd ..` | Retrocede un directorio | `cd ..` | `Set-Location ..` |
| Crear carpeta | `mkdir nombre` | `mkdir documentos` | `mkdir nombre` | `New-Item -ItemType Directory -Name "nombre"` |
| Eliminar carpeta vacía | `rmdir nombre` | `rmdir carpeta_vacia` | `rmdir nombre` | `Remove-Item -Path "nombre"` |
| Eliminar carpeta con contenido | `rm -r nombre` | Cuidado: elimina todo dentro | `rm -r nombre` | `Remove-Item -Recurse -Path "nombre"` |
| Crear archivo vacío | `touch archivo.txt` | `touch hola.txt` | `type nul > archivo.txt` | `New-Item -ItemType File -Name "archivo.txt"` |
| Copiar archivo | `cp origen destino` | `cp doc.txt /backup/` | `copy origen destino` | `Copy-Item -Path "origen" -Destination "destino"` |
| Mover/renombrar | `mv origen destino` | `mv viejo.txt nuevo.txt` | `move origen destino` | `Move-Item -Path "origen" -Destination "destino"` |
| Ver contenido archivo | `cat archivo.txt` | Muestra todo el contenido | `type archivo.txt` | `Get-Content "archivo.txt"` |
| Copiar contenido a otro | No directo simple | Usar `>` o `>>` | `clip < archivo.txt` | `Get-Content | Set-Clipboard` |

### 7.2.2 Permisos y Propietarios

| Propósito | Comando Linux | Ejemplo | Comentario |
|-----------|---------------|---------|------------|
| Ver permisos | `ls -l` | `ls -l archivo.txt` | Muestra `-rw-r--r--` etc. |
| Cambiar permisos | `chmod` | `chmod 755 script.sh` | 7=rwx dueño, 5=rx grupo, 5=rx otros |
| Permisos numéricos: | | | |
| - Lectura (4) | `r` | | |
| - Escritura (2) | `w` | | |
| - Ejecución (1) | `x` | | |
| - Ninguno (0) | `-` | | |
| Ejemplo 755: | `4+2+1=7` dueño, `4+1=5` grupo, `4+1=5` otros | | |
| Cambiar dueño | `chown` | `chown usuario:grupo archivo.txt` | Requiere permisos de root/admin |
| Ver dueño/grupo | `ls -l` | La segunda y tercera columna | `usuario usuario` |

### 7.2.3 Búsqueda y Filtrado

| Propósito | Comando Linux | Ejemplo | Descripción |
|-----------|---------------|---------|-------------|
| Buscar en contenido de archivos | `grep` | `grep "error" log.txt` | Busca la cadena "error" en el archivo |
| Búsqueda insensible a mayúsculas/minúsculas | `grep -i` | `grep -i "Error" log.txt` | No distingue mayúsculas |
| Mostrar número de línea | `grep -n` | `grep -n "error" log.txt` | Añade el número de línea donde aparece |
| Invertir búsqueda (mostrar lo que NO coincide) | `grep -v` | `grep -v "OK" log.txt` | Muestra líneas sin "OK" |
| Buscar archivos por nombre | `find` | `find . -name "*.txt"` | Busca todos los .txt en directorio actual y subdirectorios |
| Buscar por tamaño | `find -size` | `find /home -size +100M` | Archivos mayores a 100MB |
| Buscar por fecha de modificación | `find -mtime` | `find . -mtime -7` | Modificado en los últimos 7 días |
| Buscar y reemplazar en línea | `sed` | `sed -i 's/hola/adiós/g' archivo.txt` | Reemplaza "hola" por "adiós" en todo el archivo |

### 7.2.3 Redes y Sistema

| Propósito | Comando Linux | Ejemplo | Equivalente Windows |
|-----------|---------------|---------|---------------------|
| Ver dirección IP | `ip a` | `ip a show eth0` | `ipconfig` |
| Probar conectividad | `ping` | `ping -c 4 google.com` | `ping -n 4 google.com` (Windows usa -c en lugar de -n, o -n para número de paquetes) |
| Ver procesos | `ps aux` | `ps aux | grep nombre` | `tasklist` |
| Matar proceso | `kill PID` | `kill 1234` | `taskkill /pid 1234` |
| Detener proceso forzado | `kill -9 PID` | `kill -9 1234` | `taskkill /pid 1234 /f` |
| Ver espacio en disco | `df -h` | `df -h` | `diskpart` o `wmic logicaldisk get size,freespace,caption` |
| Ver memoria usada | `free -h` | `free -h` | `wmic computersystem get TotalPhysicalMemory` |

### 7.2.4 Administración de Paquetes

| Distribución | Instalar | Actualizar | Buscar | Describir |
|--------------|----------|------------|--------|-----------|
| **Debian/Ubuntu** | `sudo apt install paquete` | `sudo apt update && sudo apt upgrade` | `apt search paquete` | `apt show paquete` |
| **Fedora** | `sudo dnf install paquete` | `sudo dnf upgrade` | `dnf search paquete` | `dnf info paquete` |
| **Arch Linux** | `sudo pacman -S paquete` | `sudo pacman -Syu` | `pacman -Ss paquete` | `pacman -Qi paquete` |
| **Snap (multi-distro)** | `sudo snap install paquete` | `sudo snap refresh paquete` | `snap find paquete` | `snap info paquete` |
| **Flatpak (multi-distro)** | `flatpak install ref` | `flatpak update` | `flatpak search ref` | `flatpak info ref` |

## 7.3 Historia de los Comandos de Linux Más Importantes

### 7.3.1 `ls` (List) - El comando más antiguo

**Orígenes (1970s):**
- `ls` fue uno de los primeros comandos incluidos en **Unix Version 1** (1971).
- Su nombre proviene de "list directory contents" (listar contenido de directorio).
- En los primeros sistemas Unix, no tenía banderas (flags); simplemente listaba los nombres de los archivos.

**Evolución:**
- **Versión AT&T Unix (1980s):** Se añadieron las banderas `-a` (mostrar archivos ocultos) y `-l` (formato largo con permisos, dueño, tamaño).
- **BSD Unix:** Añadió `-t` (ordenar por fecha de modificación) y `-r` (ordenar inversamente).
- **GNU coreutils (1990s-presente):** `ls` se mantuvo como comando estándar, aunque se recomendó `ls --almost-all` y `ls -h` (tamaños human-readable).

**Dato curioso:**
- En 2019, el creador de Linux, Linus Torvalds, bromeó diciendo que `ls` era su comando favorito porque "nunca falla y siempre hace lo que espera".
- El comando `ls` es tan fundamental que existe un dicho en la comunidad: "When in doubt, `ls`" (cuando dudas, lista).

### 7.3.2 `cd` (Change Directory) - El navegador esencial

**Orígenes (1970s):**
- `cd` forma parte de los comandos básicos de **Unix desde sus inicios** (principios de la década de 1970).
- Originalmente llamado `chdir` en la programación de sistema C.
- Su propósito era sencillo: cambiar el directorio de trabajo actual para que los demás comandos supieran en qué contexto operar.

**Evolución:**
- **Rutas absolutas vs. relativas:** Desde el principio soportó ambas. `cd /home/usuario` (absoluto) y `cd ../documentos` (relativo).
- **Variable $HOME:** El comando `cd` sin argumentos siempre regresa al directorio del usuario, definido por la variable de entorno `$HOME` (o `%USERPROFILE%` en Windows).
- **Pilha de directorios:** Versiones modernas integran `pushd` y `popd` para mantener una pila de directorios visitados.

**Dato curioso:**
- El comando `cd` es tan básico que casi ningún tutorial de Linux lo incluye explícitamente, asumiendo que el usuario ya sabe usarlo.
- En algunos shells antiguos, `cd` podía fallar silenciosamente si el directorio no existía, dejando al usuario en el mismo lugar sin aviso.

### 7.3.3 `grep` (Global Regular Expression Print) - El buscador de texto

**Orígenes (1973):**
- Creado por **Ken Thompson** en 1973 para **Unix Version 4**.
- El nombre es una abstracción del comando del editor `ed`: `g/re/p` significaba "global search for regular expression and print" (buscar globalmente una expresión regular e imprimir).
- Se usaba para filtrar salidas de otros comandos: `grep "patrón" archivo`.

**Evolución:**
- **Soporte de expresiones regulares:** Inicialmente solo expresiones regulares básicas (BRE). Después se añadieron expresiones extendidas con `grep -E` o `egrep`.
- **Opciones populares:** `-i` (insensible a mayúsculas/minúsculas), `-r` (buscar recursivamente), `-n` (mostrar número de línea), `-v` (invertir búsqueda).
- **Herramienta estándar:** `grep` se convirtió en el estándar de la industria para búsqueda de texto en sistemas Unix.

**Dato curioso:**
- La popularidad de `grep` es tan grande que el término se ha convertido en verbo en la comunidad de TI: "grep that log for errors" (busca en ese log los errores).
- Existe un juego de acertijos llamado "Grep" donde los jugadores compiten por escribir el comando más corto para lograr un resultado específico.
- En 2008, el comando `grep` fue elegido como uno de los 10 comandos más importantes de la historia de la computación por el Museo de la Historia de la Computación.

### 7.3.4 `cat` (Concatenation) - El multi-talentoso

**Orígenes (1971):**
- Incluido en **Unix Version 1** (la primera versión de Unix, lanzada en 1971).
- `cat` significa "concatenation" (concatenación).
- Su propósito original era **unir varios archivos en uno solo**: `cat archivo1 archivo2 > combined.txt`.

**Evolución:**
- **Ver contenido:** Rápidamente se descubrió que `cat archivo` mostraba el contenido en pantalla (ya que los terminals de la época no tenían scrollback).
- **Crear archivos vacíos:** `touch` originalmente se hacía con `cat > nuevo_archivo` (escribir y salir).
- **Eliminar el último carácter:** `command | head -n -1` (alternativa moderna a la antigua función de `cat`).

**Dato curioso:**
- `cat` es uno de los comandos más frecuentemente ejecutados en cualquier sistema Linux, junto con `ls` y `cd`.
- El nombre cortito no fue por accidente: los creadores de Unix querían que los comandos fuesen tan cortos como para teclearlos rápidamente sin pensar.
- En 1996, Larry Wall (creador de Perl) comentó: "cat es el comando más abusable de la historia de Unix. Lo uso para todo: ver archivos, concatenar, crear, casi nada se me escapa a cat".

### 7.3.5 `ps` (Process Status) - El gestor de procesos

**Orígenes (1970s):**
- Forma parte de los comandos básicos de **Unix desde principios de la década de 1970**.
- Originalmente diseñado para mostrar el **ID del proceso (PID)** y el nombre del comando en ejecución.

**Evolución:**
- **Variantes históricas:**
  - `ps aux`: Variante **BSD** (Berkeley Software Distribution). Muestra todos los procesos para todos los usuarios con detalles extensos (CPU, memoria, tiempo de actividad).
  - `ps -ef`: Variante **System V**. Muestra todos los procesos con formato completo.
  - `ps -ef | head -20`: Los primeros 20 procesos del sistema.
- **Integración moderna:** Hoy en día, `ps` suele formar parte de `procps`, el paquete de utilidades de proceso en casi todas las distribuciones Linux.
- **Reemplazo:** Muchos usuarios modernos prefieren `htop` o `bpytop` (interactive) ya que `ps` muestra información estática.

**Dato curioso:**
- El formato de salida de `ps aux` tiene un header mítico que los administradores de sistemas memorizan:
  ```
  USER PID %CPU %MEM VSZ RSS TTY STAT START TIME COMMAND
  ```
- En los primeros Unix, `ps` mostraba solo la información necesaria para el sistema de multitarea: quién usaba el CPU y memoria.
- El comando `ps` inspiró la creación del famoso gráfico de actividad del sistema que se muestra en muchas películas "hacker", donde vemos líneas verdes cayendo por la pantalla con nombres de procesos.

### 7.3.6 `sudo` (SuperUser DO) - El poder administrativo

**Orígenes (1980):**
- Agregado a **Berkeley Software Distribution (BSD) en 1980** por **Bob Fabbish**.
- Antes de `sudo`, la única forma de ejecutar comandos como superusuario era iniciar sesión directamente como `root`, lo cual era peligroso.

**Evolución:**
- **Propósito original:** Permitir a usuarios específicos ejecutar comandos concretos como root sin conocer la contraseña de root.
- **Políticas de seguridad:** Con el tiempo, `sudo` evolucionó para llevar un log de cada comando ejecutado (`/var/log/sudo-io.log`), tiempo, usuario y comando.
- **Alternativas modernas:**
  - `doas`: Creado para OpenBSD, más simple y con configuración más segura.
  - `polkit`: Para gestionar permisos gráficos en entornos de escritorio (GNOME/KDE).
- **Configuración:** El archivo `/etc/sudoers` define quién puede ejecutar qué comandos con qué restricciones.

**Dato curioso:**
- El nombre `sudo` es un acrónimo recursivo: "superuser do" (superusuario haz), jugando con la idea de que el comando te hace hacer cosas de superusuario.
- En la película "The Matrix" (1999), el comando `sudo` fue parodiado en algunos memes de la comunidad tecnológica por su asociación con "tener permisos de administrador".
- En 2019, se descubrió una vulnerabilidad crítica en `sudo` (CVE-2019-14287, llamada "Baron Samedit") que permitía a cualquier usuario ejecutar comandos como root sin contraseña, afectando a millones de sistemas. Fue parcheado en pocas horas.

### 7.3.7 `find` - El buscador de archivos

**Orígenes (1970s):**
- Forma parte de **Unix desde sus primeros días**, aunque su documentación formal apareció a mediados de 1970.
- `find` fue diseñado para recorrer el sistema de archivos y aplicar acciones a los archivos encontrados.

**Evolución:**
- **Sintaxis original:** `find . -name "pattern"` buscaba archivos por nombre en el directorio actual.
- **Funciones añadidas:** `-type f` (solo archivos), `-type d` (solo directorios), `-size +100M` (mayor a 100MB), `-mtime -7` (modificado en los últimos 7 días).
- **Integración:** Forma la base de muchos comandos modernos como `locate` (que usa una base de datos indexada para búsquedas más rápidas).

**Dato curioso:**
- La sintaxis de `find` se considera una de las más potentes pero también más intimidantes de aprender para principiantes.
- Existe un chiste en la comunidad: "Find es tan potente que un usuario de Linux principiante puede eliminar todo su sistema de archivos en un solo comando si no tiene cuidado".
- La opción `-exec` de `find` permite ejecutar cualquier comando sobre cada archivo encontrado: `find . -name "*.tmp" -exec rm {} \;` elimina todos los archivos .tmp.

## 7.4 Cuadro Comparativo Completo: Windows vs Linux

| Tarea | Comando Windows (cmd) | Comando Linux | Observación |
|-------|----------------------|---------------|-------------|
| Abrir terminal | `cmd` o `wt` | `gnome-terminal`, `x-terminal-emulator`, `konsole` | Cada distro tiene su terminal por defecto |
| Ver directorio actual | `cd` (solo) o `cd %USERPROFILE%` | `pwd` | Linux muestra ruta completa por defecto |
| Listar archivos | `dir` | `ls` | `ls` tiene más opciones por defecto |
| Crear carpeta | `mkdir` | `mkdir` | Idéntico en ambos |
| Eliminar archivo | `del archivo.txt` | `rm archivo.txt` | `del` solo borra, `rm` puede ser más potente |
| Copiar archivo | `copy origen destino` | `cp origen destino` | Mismos nombres de comando |
| Mover/renombrar | `move origen destino` | `mv origen destino` | Idénticos |
| Ver IP | `ipconfig` | `ip a` | `ipconfig` es más resumido en Windows |
| Probar red | `ping -n 4 www.google.com` | `ping -c 4 www.google.com` | Windows usa `-n`, Linux `-c` |
| Ver procesos | `tasklist` | `ps aux` | `tasklist` menos detalles que `ps aux` |
| Matar proceso | `taskkill /pid 1234` | `kill 1234` | Windows: `/f` para forzar, Linux: `-9` para forzar |
| Actualizar sistema | `winget update` o `choco upgrade all` | `sudo apt update && sudo apt upgrade` | Gestores de paquetes diferentes |
| Instalar programa | `choco install nombre` | `sudo apt install nombre` | Distribución de paquetes distinta |
| Ver espacio disco | `diskpart` o `wmic` | `df -h` | `df -h` es el más directo en Linux |
| Ver memoria | `free` (no es comando nativo, usa utilidades) | `free -h` | `free -h` muestra total/usado/disponible |
| Ver sistema de archivos | `fsutil` | `lsblk` o `fdisk -l` | `lsblk` lista todos los dispositivos en árbol |

## 7.5 Los 10 Mandamientos de la Terminal para Principiantes

1. **Siempre verifica antes de borrar:** Usa `ls` primero para verificar qué archivos afectará un `rm *`.
2. **Usa `man` cuando dudes:** `man comando` siempre te dará la ayuda oficial y opciones.
3. **Copia de seguridad:** Antes de hacer cambios drásticos (`chmod 777`, `rm -rf /`), haz un backup.
4. **Aprende los comodines:** `*` (cualquier cosa) y `?` (un carácter) te ahorrarán mucho tecleo.
5. **Las mayúsculas importan:** En Linux `Archivo.txt` y `archivo.txt` pueden ser archivos distintos.
6. **No uses `sudo` por costumbre:** Solo cuando el sistema te pida permisos de "root" o "administrador".
7. **Usa comillas:** Siempre envolvía rutas y texto con espacios en comillas: `cd "mis documentos"`.
8. **Flecha arriba:** En la terminal, ` ↑` recupera el comando anterior. ` ↓` avanza.
9. **Redirige la salida:** `comando > archivo.txt` guarda la salida en un archivo; `comando >> archivo.txt` añade al final.
10. **Paciencia:** La terminal perdona los errores, pero algunos comandos (`rm`, `fdisk`) pueden destruir datos si se usan sin cuidado.

## 7.6 Recursos para Practicar

### 7.6.1 Entornos de Prueba Seguros
- **Docker:** Ejecutar Linux en un contenedor aislado.
- **VirtualBox/VMware:** Máquina virtual completa para probar sin riesgos.
- **Termux (Android):** Entorno de Linux en tu teléfono (limitado pero útil).
- **Play with Docker (online):** <https://labs.play-with-docker.com/> - No requiere instalación.

### 7.6.2 Ejercicios Recomendados
1. Navega por tu directorio personal solo con la terminal (sin usar el ratón).
2. Crea una estructura de carpetas para un proyecto ficticio y muévela/rótala.
3. Busca un archivo que hayas creado hace más de 30 días con `find -mtime +30`.
4. Usa `grep` para encontrar una palabra en un archivo de log.
5. Cambia los permisos de un script con `chmod` y ejecútalo.
6. Actualiza el sistema de forma segura usando el gestor de paquetes.

### 7.6.3 Comunidades de Ayuda
- **Stack Exchange:** <unix.stackexchange.com>
- **Reddit:** r/linux4noobs, r/bash
- **Documentación oficial:** <tldp.org> (The Linux Documentation Project)
- **Man pages:** `man <comando>` siempre disponible en el terminal.

## 7.7 Conclusión

Dominar la línea de comandos en Linux es un viaje, no un destino. Empieza con los comandos básicos de esta guía, practica diariamente y gradualmente descubrirás atajos y herramientas que harán tu experiencia informática más eficiente, potente y divertida. Recuerda: cada experto en Linux empezó siendo principiante, y el primer comando que aprendiste (`cd`, `ls`, `cat`) sigue siéndolo hoy.

---

**Próximo paso:** Después de dominar estos comandos, explora la redirección de entrada/salida (`>`, `>>`, `|`), bucles en shell y scripting básico para automatizar tareas repetitivas.