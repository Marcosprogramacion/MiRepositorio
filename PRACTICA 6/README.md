# redtool.py

## Descripción

`redtool.py` es una herramienta de línea de comandos en Python que permite validar direcciones IPv4, consultar el nombre y la dirección MAC de la tarjeta de red activa y comprobar mediante `ping` si una máquina está presente en la red. Los modificadores pueden utilizarse de forma individual o combinada respetando el orden de ejecución requerido.

## Requisitos

* **Lenguaje:** Python 3.9 o superior (por el uso de anotaciones de tipo integradas como `list[str]` y `tuple[bool, str]`).
* **Dependencias:** Ninguna librería externa; emplea únicamente módulos de la biblioteca estándar de Python (`argparse`, `os`, `platform`, `subprocess` y `sys`).
* **Sistemas operativos soportados:** Windows y Linux.

## Uso

Sintaxis general del módulo:

```bash
python redtool.py [-ping] [-ip DIRECCION] [-mac]
```

> **Regla importante de `-ping`:** Cuando se utilice `-ping`, debe ser siempre el **primer argumento** de la ejecución e ir seguido inmediatamente de `-ip DIRECCION`. Opcionalmente puede añadirse `-mac` al final (`python redtool.py -ping -ip DIRECCION -mac`).

### Ejemplos de ejecución

**1. Validar una dirección IPv4 correcta (`-ip`) — Código de salida `0`**

```bash
$ python redtool.py -ip 192.168.1.10
[OK] La IP 192.168.1.10 es válida.
```

**2. Validar una dirección IPv4 incorrecta (`-ip`) — Código de salida `1`**

```bash
$ python redtool.py -ip 192.168.1
[ERROR] La IP 192.168.1 no es válida: debe tener 4 octetos separados por puntos y tiene 3.

$ python redtool.py -ip 1..2.3
[ERROR] La IP 1..2.3 no es válida: el octeto 2 está vacío.

$ python redtool.py -ip 10.a.0.1
[ERROR] La IP 10.a.0.1 no es válida: el octeto 2 ('a') no es un número.

$ python redtool.py -ip 256.1.1.1
[ERROR] La IP 256.1.1.1 no es válida: el octeto 1 (256) está fuera del rango 0-255.

$ python redtool.py -ip 192.168.01.1
[ERROR] La IP 192.168.01.1 no es válida: el octeto 3 ('01') tiene ceros a la izquierda.
```

**3. Obtener la tarjeta activa y su MAC (`-mac`) — Código de salida `0`**

```bash
$ python redtool.py -mac
Interfaz activa: Wi-Fi
MAC: 3C:52:82:A1:7F:0B
```

**4. Validar IP y consultar MAC simultáneamente (`-ip` y `-mac`) — Código de salida `0`**

```bash
$ python redtool.py -ip 10.0.0.1 -mac
[OK] La IP 10.0.0.1 es válida.
Interfaz activa: eth0
MAC: 00:1A:2B:3C:4D:5E
```

**5. Comprobar presencia con `-ping` a una máquina que responde — Código de salida `0`**

```bash
$ python redtool.py -ping -ip 192.168.1.1
[OK] La IP 192.168.1.1 es válida.
[OK] La máquina 192.168.1.1 está presente en la red (responde al ping).
```

**6. Comprobar presencia con `-ping` a una máquina que no responde — Código de salida `3`**

```bash
$ python redtool.py -ping -ip 192.168.1.250
[OK] La IP 192.168.1.250 es válida.
[ERROR] La máquina 192.168.1.250 no responde: no está presente en la red o bloquea el ping.
```

**7. Comprobar presencia con `-ping` y una IP no válida (no ejecuta `ping`) — Código de salida `1`**

```bash
$ python redtool.py -ping -ip 192.168.1.300
[ERROR] La IP 192.168.1.300 no es válida: el octeto 4 (300) está fuera del rango 0-255.
```

**8. Combinar `-ping`, `-ip` y `-mac` — Código de salida `0`**

```bash
$ python redtool.py -ping -ip 8.8.8.8 -mac
[OK] La IP 8.8.8.8 es válida.
[OK] La máquina 8.8.8.8 está presente en la red (responde al ping).
Interfaz activa: eth0
MAC: 00:1A:2B:3C:4D:5E
```

**9. Uso incorrecto de `-ping` o sin argumentos — Código de salida `2` / `0`**

```bash
$ python redtool.py -ping
[ERROR] El modificador -ping debe ir seguido de -ip DIRECCION.

$ python redtool.py -ip 192.168.1.1 -ping
[ERROR] El modificador -ping debe ser el primer argumento: python redtool.py -ping -ip DIRECCION

$ python redtool.py
usage: redtool.py [-h] [-ping] [-ip DIRECCION] [-mac]
```

## Funcionamiento

### 1. Validación de direcciones IPv4 (`validar_ip` y `formato_ip`)

Sin utilizar `ipaddress` ni expresiones regulares, la dirección introducida se divide mediante `split(".")` y se verifican de forma secuencial las siguientes condiciones:

1. Que la cadena no esté vacía ni contenga espacios en los extremos.
2. Que existan exactamente **4 octetos** separados por puntos.
3. Que ningún octeto esté vacío (por ejemplo, `1..2.3`).
4. Que cada octeto pueda convertirse a entero (`int()`).
5. Que ningún octeto de más de un dígito empiece por `"0"` (evitando ceros a la izquierda como `01` o `00`, pero permitiendo `0`).
6. Que el valor numérico de cada octeto esté en el rango `0 <= valor <= 255`.

Si la validación falla al usar `-ping -ip DIRECCION`, se muestra directamente el motivo del error, se devuelve el código de salida `1` y **no** se lanza el comando `ping`.

### 2. Obtención de la dirección MAC activa (`obtener_mac_activa`)

* **En Linux (`obtener_mac_linux`):**
  1. Lee `/proc/net/route` buscando la interfaz con destino `00000000` (ruta por defecto) distinta de `lo`.
  2. Comprueba su estado en `/sys/class/net/<interfaz>/operstate` y lee su dirección física en `/sys/class/net/<interfaz>/address`.
  3. Si no hay ruta por defecto activa, recorre `/sys/class/net` para seleccionar la primera interfaz distinta de `lo` con estado `up` y MAC válida.
* **En Windows (`obtener_mac_windows`):**
  1. Ejecuta `["ipconfig", "/all"]` mediante `subprocess.run()` con codificación `oem`, sin utilizar `shell=True`.
  2. Analiza la salida descartando adaptadores *loopback* y prioriza el adaptador activo que tenga una puerta de enlace predeterminada (*Default Gateway*) configurada.
* En ambos sistemas, `limpiar_mac()` normaliza la dirección al formato estándar `AA:BB:CC:DD:EE:FF`.

### 3. Comprobación de presencia en red con `ping` (`comprobar_host`)

* **Detección del sistema operativo:** Se utiliza `platform.system().lower()` para distinguir entre `"windows"` y `"linux"`.
* **Comandos y parámetros utilizados:**
  * **Windows:** `["ping", "-n", "1", "-w", "1000", ip]`, donde `-n 1` envía un único paquete ICMP y `-w 1000` fija un tiempo máximo de espera de `1000` milisegundos (1 segundo).
  * **Linux:** `["ping", "-c", "1", "-W", "1", ip]`, donde `-c 1` envía un único paquete ICMP y `-W 1` fija un tiempo máximo de espera de `1` segundo.
* **Ejecución segura:** El comando se lanza con `subprocess.run(..., capture_output=True, text=True, timeout=3.0)` pasando los argumentos como **lista**, sin `shell=True` y sin imprimir la salida nativa del comando por pantalla.
* **Interpretación del resultado:**
  * **Linux:** El host se considera presente si `returncode == 0`.
  * **Windows:** Además de comprobar `returncode == 0`, se verifica que la salida estándar contenga `"ttl="` (insensible a mayúsculas/minúsculas) para evitar falsos positivos cuando Windows devuelve código `0` ante mensajes como *"Host de destino inaccesible"*.
  * Si el host responde, `comprobar_host(ip)` devuelve `True` (código de salida `0`); en caso contrario devuelve `False` (código de salida `3`).

## Reutilización y uso de IA

* **Código reutilizado de la práctica anterior (`redtool.py`):**
  * La lógica base de validación por octetos (`formato_ip`), la normalización de direcciones MAC (`limpiar_mac`) y la obtención de la tarjeta activa tanto en Linux (`buscar_red_defecto_linux`, `leer_mac_linux`, `buscar_interfaz_linux`, `obtener_mac_linux`) como en Windows (`obtener_mac_windows` y `obtener_mac_activa`).
* **Código añadido o modificado en esta práctica:**
  * Incorporación de `validar_ip(ip)` como función envoltorio que comprueba el formato general de la cadena antes de delegar en `formato_ip`.
  * Incorporación de `comprobar_host(ip)` para realizar la comprobación de presencia mediante `ping` multiplataforma con `platform.system()` y `subprocess.run()`.
  * Incorporación de `validar_posicion_ping(argv)` para controlar mediante `sys.argv` que `-ping` aparezca únicamente en primera posición y seguido de `-ip DIRECCION`.
  * Actualización de `main()` para gestionar la combinación `-ping -ip DIRECCION -mac`, los mensajes de salida y los códigos de retorno (`0`, `1`, `2` y `3`).
  * Manejo de excepciones (`try/except`) en lectura de ficheros de red y ejecución de subprocesos (`OSError`, `subprocess.SubprocessError`).
* **Declaración de uso de herramientas de IA:**
  * Se ha consultado asistencia de IA como apoyo para estructurar y revisar las funciones `validar_ip()`, `comprobar_host()`, `validar_posicion_ping()` y la adaptación de `main()` sin bucles `while True`, `continue` ni `break`, verificando y comprendiendo el funcionamiento de cada bloque implementado.

## Pruebas realizadas

Se han verificado los siguientes casos de prueba en terminal:

| Caso de prueba | Comando ejecutado | Código salida | Resultado esperado |
| :--- | :--- | :---: | :--- |
| IP válida | `python redtool.py -ip 192.168.1.10` | `0` | Mensaje `[OK]` de IP válida |
| IP con 3 octetos | `python redtool.py -ip 192.168.1` | `1` | Error indicando que tiene 3 octetos |
| IP con octeto vacío | `python redtool.py -ip 1..2.3` | `1` | Error indicando octeto vacío |
| IP no numérica | `python redtool.py -ip 10.a.0.1` | `1` | Error indicando octeto no numérico |
| IP fuera de rango | `python redtool.py -ip 256.1.1.1` | `1` | Error indicando rango `0-255` |
| IP con ceros a la izquierda | `python redtool.py -ip 192.168.01.1` | `1` | Error indicando ceros a la izquierda |
| Consulta de MAC | `python redtool.py -mac` | `0` | Muestra interfaz activa y MAC |
| IP y MAC juntas | `python redtool.py -ip 10.0.0.1 -mac` | `0` | Muestra validación IP y luego MAC |
| Ping a host activo | `python redtool.py -ping -ip 127.0.0.1` | `0` | Valida IP y confirma respuesta al ping |
| Ping a host inactivo | `python redtool.py -ping -ip 192.168.1.250` | `3` | Valida IP e indica que no responde |
| Ping con IP inválida | `python redtool.py -ping -ip 192.168.1.300` | `1` | Muestra error de IP y no ejecuta ping |
| Ping, IP y MAC juntos | `python redtool.py -ping -ip 8.8.8.8 -mac` | `0` | Muestra IP, ping y tarjeta activa |
| `-ping` sin `-ip` | `python redtool.py -ping` | `2` | Error de sintaxis de `-ping` |
| `-ping` mal posicionado | `python redtool.py -ip 192.168.1.1 -ping` | `2` | Error indicando que `-ping` va primero |
| Sin argumentos | `python redtool.py` | `0` | Muestra línea `usage:` del programa |

## Autor

* **Nombre:** Marcos Martín Reinón
* **Curso:** 1º DAW A
* **Instituto:** IES Rafael Alberti
* **Fecha:** 02/12/2026