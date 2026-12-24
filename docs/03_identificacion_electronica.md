# Guía 3: Métodos de Identificación Electrónica

## 3.1 Introducción

La identificación electrónica (e-ID) es esencial para acceder a trámites online de la Administración Pública, especialmente en la Comunidad de Madrid. A continuación se describen los métodos disponibles y cómo configurarlos.

## 3.2 Clave madrid

### 3.2.1 Qué es
Clave madrid es el sistema de identificación electrónica de la Comunidad de Madrid, gratuito y disponible para todos los empadronados en la región.

### 3.2.2 Cómo obtenerla
1. **Empadronamiento:** Es necesario estar empadronado en la Comunidad de Madrid.
2. **Solicitud online:** A través del portal [madrid.org](https://www.madrid.org/clavemadrid).
3. **Solicitud presencial:** En cualquier oficina de empleo o registro civil con DNI/NIE y empadronamiento.
4. **Validación:** Recibirá un SMS o correo con un código de validación para completar el registro.

### 3.2.3 Uso y aplicaciones
- Acceso a la Oficina Virtual de la Comunidad de Madrid.
- Solicitud de cita previa en oficinas de empleo.
- Inscripción en cursos de formación.
- Consulta de prestaciones y ayudas.

### 3.2.4 Recuperación de Clave
- Si se olvida la contraseña, se puede recuperar mediante la validación SMS/email o acudiendo presencialmente con el DNI.

## 3.3 Certificado Digital (FNMT-RCM)

### 3.3.1 Qué es
El certificado digital emitido por la **Fábrica Nacional de Moneda y Timbre - Real Casa de la Moneda (FNMT-RCM)** es una firma electrónica con validez jurídica que identifica de manera única a una persona o entidad.

### 3.3.2 Cómo obtenerlo
1. **Solicitud:** A través de la web de FNMT ([firmaelectronica.gob.es](https://firmaelectronica.gob.es)) o en sus oficinas presenciales.
2. **Tipos de certificado:**
   - **Persona física:** Para individuos (coste aproximado: 15-20€, renovación cada 3 años).
   - **Persona jurídica:** Para empresas y organismos.
3. **Instalación:** El certificado se instala en el navegador o en un dispositivo de almacenamiento (tarjeta USB, tarjeta inteligente).

### 3.3.3 Uso con Linux
- **Firefox:** Soporta nativamente los certificados FNMT-RCM.
- **Chrome/Chromium:** Requiere la instalación de `pkcs11` o el navegador **Firefox** para una mejor compatibilidad.
- **Línea de comandos:** Utilizar herramientas como `openssl` o `certutil` con el módulo PKCS#11 correspondiente.

### 3.3.4 Verificación de certificado
```bash
# Listar certificados instalados en Firefox/Chrome
certutil -L -d sql:$HOME/.pki/nssdb

# Verificar un certificado específico
openssl x509 -in certificado.pem -text -noout
```

## 3.4 DNIe (DNI electrónico)

### 4.1 Qué es
El DNI electrónico (DNIe) es el documento de identidad español que incorpora un certificado electrónico integrado. Permite firmar documentos y identificarse ante la Administración.

### 3.4.2 Requisitos
- DNI actualizado (versión actual con chip).
- Lector de tarjetas inteligente (USB).
- Software de soporte:
    - **Linux:** `pcscd`, `opensc`, `cnijfilter` (dependiendo de la distribución).
    - **Navegadores:** Firefox soporta DNIe de forma nativa; Chrome requiere complementos.

### 3.4.3 Configuración en Linux
1. Instalar los paquetes necesarios:
   ```bash
   sudo apt install pcscd opensc
   ```
2. Insertar el DNI en el lector y acceder a las páginas web que lo requieran.
3. En Firefox: `about:preferences#privacy -> Certificates -> View certificates` para verificar la instalación.

## 3.5 Cl@ve Permanente

### 3.5.1 Qué es
Clave permanente es un sistema de identificación nacional (no solo de la Comunidad de Madrid) que permite identificarse de forma segura en cualquier Administración Pública de España.

### 3.5.2 Obtención
- Solicitar a través de [clave.gob.es](https://www.clave.gob.es).
- Requieren identificación presencial en una oficina de policía o registro con el DNI.
- Se recibe un código móvil y un código de permanencia.

### 3.5.3 Ventajas
- Sirve para cualquier trámite en cualquier Administración autonómica o estatal.
- Más seguro que las credenciales específicas de cada comunidad.

## 3.6 Tabla Comparativa de Métodos

| Método | Ámbito | Costo | Compatibilidad | Complejidad |
|--------|--------|-------|----------------|-------------|
| Clave madrid | Comunidad de Madrid | Gratuito | Oficinas madrid.org | Baja |
| Certificado digital | Nacional | 15-20€ | Cualquier web | Media-Alta |
| DNIe | Nacional (con DNI) | Incluido en DNI | Requiere lector | Media |
| Cl@ve Permanente | Nacional | Gratuito | Cualquier web estatal | Baja-Media |

## 3.7 Recomendaciones
1. Tener siempre al menos **dos métodos** de identificación electrónica configurados (ej. Clave madrid + Certificado digital).
2. Mantener actualizado el navegador y el sistema operativo para asegurar la compatibilidad con los certificados.
3. Realizar una copia de seguridad del certificado digital en un dispositivo seguro (no en la misma máquina si es posible).
4. Probar la identificación en una web de prueba antes de un trámite importante.