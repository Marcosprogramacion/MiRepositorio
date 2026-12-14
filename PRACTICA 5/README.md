# redtool.py

* **Nombre:** Marcos Martín Reinón
* **Curso:** 1º DAW A
* **Instituto:** IES Rafael Alberti
* **Fecha:** 30/11/2026

## Descripción

`redtool.py` es una herramienta de línea de comandos desarrollada en Python que permite comprobar si una dirección IPv4 tiene un formato válido y obtener el nombre y la dirección MAC de la tarjeta de red activa del equipo. Ambos modificadores pueden ejecutarse por separado o de forma conjunta en una misma llamada.

## Requisitos

* **Lenguaje:** Python 3.9 o superior (por el uso de anotaciones de tipo como `list[str]`).
* **Dependencias:** Ninguna librería externa; utiliza únicamente módulos de la biblioteca estándar (`os`, `subprocess`, `sys` y `argparse`).
* **Sistemas operativos soportados:** Linux y Windows.

## Uso

Sintaxis general del programa:

```bash
python redtool.py [-h] [-ip DIRECCION] [-mac]
```

### Ejemplos de ejecución

**1. Validar una dirección IP (`-ip`)**

```bash
$ python redtool.py -ip 192.168.1.10
[OK] La IP 192.168.1.10 es válida.
```

```bash
$ python redtool.py -ip 192.168.01.1
[ERROR] La IP 192.168.01.1 no es válida: el octeto 3 ('01') tiene ceros a la izquierda.
```

**2. Obtener la MAC de la tarjeta activa (`-mac`)**

```bash
$ python redtool.py -mac
Interfaz activa: Wi-Fi
MAC: 3C:93:82:A1:7F:08
```

**3. Usar ambos modificadores a la vez**

```bash
$ python redtool.py -ip 10.0.0.1 -mac
[OK] La IP 10.0.0.1 es válida.
Interfaz activa: eth0
MAC: 08:1A:2B:3C:4D:5F
```

## Funcionamiento

### Validación de direcciones IPv4

El programa divide la cadena recibida por los puntos (`.`) y comprueba secuencialmente que se cumplan las reglas de una dirección IPv4 sin emplear librerías específicas de red:

1. Que existan exactamente 4 octetos separados por puntos.
2. Que ningún octeto esté vacío (por ejemplo, `1..2.3`).
3. Que todos los octetos representen un número entero.
4. Que no haya ceros a la izquierda en octetos de más de una cifra (como `01` o `00`, permitiendo el `0` individual).
5. Que el valor numérico de cada octeto esté comprendido entre `0` y `255`.

### Obtención de la dirección MAC activa

* **En Linux:** Se consulta primero `/proc/net/route` buscando la interfaz asociada a la ruta por defecto (`00000000`) que no sea `lo` (*loopback*). Si no existe ruta por defecto o la interfaz está caída, se recorre `/sys/class/net` para localizar la primera interfaz con estado `up` en su fichero `operstate` y se lee su dirección hardware desde `/sys/class/net/<interfaz>/address`.
* **En Windows:** Se ejecuta el comando `ipconfig /all` mediante `subprocess.run()` y se analiza su salida línea por línea, descartando adaptadores *loopback* y dando prioridad al adaptador que tenga configurada una puerta de enlace predeterminada (*Default Gateway*) frente a otros adaptadores activos.
* En ambos sistemas, la dirección obtenida se normaliza en mayúsculas y separada por dos puntos (`AA:BB:CC:DD:EE:FF`).

## Nota adicional sobre la implementación

He utilizado funciones y métodos de cadenas como `upper()`, `replace()`, `strip()`, `split()`, `join()`, etc., porque ya los hemos visto en clase de Programación y en los requisitos del proyecto únicamente se indica que no se utilicen módulos o funciones específicas de red como `ipaddress` o similares.