"""Validador de direcciones IPv4, consulta de MAC activa y comprobación de presencia en red con ping."""

# Marcos Martin Reinon
import argparse
import os
import platform
import subprocess
import sys

CODIGO_PING_NO_RESPONDE: int = 3


def formato_ip(ip: list[str]) -> tuple[bool, str]:
    """Valida una lista de 4 octetos IPv4 y devuelve (es_valida, mensaje)."""
    error_encontrado: bool = False
    cadena_ip: str = ""
    for numero in ip:
        cadena_ip += "." + numero

    ip_limpia: str = cadena_ip[1:] if len(cadena_ip) > 0 else ""
    mensaje: str = f"[OK] La IP {ip_limpia} es válida."

    if len(ip) != 4:
        error_encontrado = True
        mensaje = (
            f"[ERROR] La IP {ip_limpia} no es válida: "
            f"debe tener 4 octetos separados por puntos y tiene {len(ip)}."
        )

    # 1. Comprobar octetos vacíos
    posicion: int = 1
    for octeto in ip:
        if not error_encontrado and octeto == "":
            error_encontrado = True
            mensaje = f"[ERROR] La IP {ip_limpia} no es válida: el octeto {posicion} está vacío."
        posicion += 1

    # 2. Comprobar que cada octeto es un número entero
    posicion = 1
    for octeto in ip:
        if not error_encontrado:
            try:
                int(octeto)
            except ValueError:
                error_encontrado = True
                mensaje = f"[ERROR] La IP {ip_limpia} no es válida: el octeto {posicion} ('{octeto}') no es un número."
        posicion += 1

    # 3. Comprobar ceros a la izquierda (ej. '01', '00', '001')
    posicion = 1
    for octeto in ip:
        if not error_encontrado and len(octeto) > 1 and octeto[0] == "0":
            error_encontrado = True
            mensaje = f"[ERROR] La IP {ip_limpia} no es válida: el octeto {posicion} ('{octeto}') tiene ceros a la izquierda."
        posicion += 1

    # 4. Comprobar rango 0-255
    posicion = 1
    for octeto in ip:
        if not error_encontrado:
            valor: int = int(octeto)
            if valor < 0 or valor > 255:
                error_encontrado = True
                mensaje = f"[ERROR] La IP {ip_limpia} no es válida: el octeto {posicion} ({valor}) está fuera del rango 0-255."
        posicion += 1

    return (not error_encontrado), mensaje


def validar_ip(ip: str) -> tuple[bool, str]:
    """Valida una dirección IPv4 en formato texto y devuelve (es_valida, mensaje)."""
    es_valida: bool = False
    mensaje: str = ""

    if not isinstance(ip, str) or ip.strip() == "":
        mensaje = "[ERROR] La IP  no es válida: debe tener 4 octetos separados por puntos y tiene 1."
    elif ip != ip.strip():
        mensaje = f"[ERROR] La IP '{ip}' no es válida: contiene espacios."
    else:
        octetos: list[str] = ip.split(".")
        es_valida, mensaje = formato_ip(octetos)

    return es_valida, mensaje


def limpiar_mac(texto_mac: str) -> str:
    """Normaliza una dirección MAC a formato AA:BB:CC:DD:EE:FF o devuelve cadena vacía si no es válida."""
    mac_sin_espacios: str = texto_mac.strip().upper().replace("-", ":")
    trozos: list[str] = mac_sin_espacios.split(":")
    es_valida: bool = len(trozos) == 6
    i: int = 0
    while i < len(trozos) and es_valida:
        parte: str = trozos[i]
        if len(parte) != 2:
            es_valida = False
        j: int = 0
        while j < len(parte) and es_valida:
            if parte[j] not in "0123456789ABCDEF":
                es_valida = False
            j += 1
        i += 1

    mac_formateada: str = ""
    if es_valida:
        mac_formateada = ":".join(trozos)
    return mac_formateada


def buscar_red_defecto_linux() -> str:
    """Busca la interfaz de red con ruta por defecto en Linux."""
    red_defecto: str = ""
    fichero_rutas: str = "/proc/net/route"
    if os.path.exists(fichero_rutas):
        try:
            with open(fichero_rutas, "r", encoding="utf-8", errors="ignore") as f:
                filas: list[str] = f.readlines()[1:]
            for fila in filas:
                columnas: list[str] = fila.strip().split("\t")
                if len(columnas) >= 3 and red_defecto == "":
                    nombre_red: str = columnas[0]
                    destino: str = columnas[1]
                    if destino == "00000000" and nombre_red != "lo":
                        red_defecto = nombre_red
        except OSError:
            red_defecto = ""
    return red_defecto


def leer_mac_linux(nombre_red: str) -> str:
    """Lee y valida la dirección MAC de una interfaz en Linux si no está caída."""
    mac_final: str = ""
    carpeta_redes: str = "/sys/class/net"
    if nombre_red != "" and nombre_red != "lo" and os.path.isdir(carpeta_redes):
        carpeta_red: str = os.path.join(carpeta_redes, nombre_red)
        archivo_hw: str = os.path.join(carpeta_red, "address")
        archivo_estado: str = os.path.join(carpeta_red, "operstate")
        estado: str = ""
        try:
            if os.path.exists(archivo_estado):
                with open(archivo_estado, "r", encoding="utf-8", errors="ignore") as f_estado:
                    estado = f_estado.read().strip().lower()
            if estado != "down" and os.path.exists(archivo_hw):
                with open(archivo_hw, "r", encoding="utf-8", errors="ignore") as f_hw:
                    mac_final = limpiar_mac(f_hw.read())
        except OSError:
            mac_final = ""
    return mac_final


def buscar_interfaz_linux() -> str:
    """Selecciona la interfaz activa principal en Linux."""
    interfaz_elegida: str = buscar_red_defecto_linux()
    if interfaz_elegida != "" and leer_mac_linux(interfaz_elegida) == "":
        interfaz_elegida = ""

    carpeta_redes: str = "/sys/class/net"
    if interfaz_elegida == "" and os.path.isdir(carpeta_redes):
        for red in sorted(os.listdir(carpeta_redes)):
            if interfaz_elegida == "" and red != "lo":
                archivo_estado: str = os.path.join(carpeta_redes, red, "operstate")
                estado: str = ""
                try:
                    if os.path.exists(archivo_estado):
                        with open(archivo_estado, "r", encoding="utf-8", errors="ignore") as f_estado:
                            estado = f_estado.read().strip().lower()
                except OSError:
                    estado = ""
                if estado == "up" and leer_mac_linux(red) != "":
                    interfaz_elegida = red
    return interfaz_elegida


def obtener_mac_linux() -> str:
    """Devuelve texto con la interfaz activa y MAC en Linux, o cadena vacía."""
    texto_salida: str = ""
    interfaz: str = buscar_interfaz_linux()
    if interfaz != "":
        mac: str = leer_mac_linux(interfaz)
        if mac != "":
            texto_salida = f"Interfaz activa: {interfaz}\nMAC: {mac}"
    return texto_salida


def obtener_mac_windows() -> str:
    """Obtiene la interfaz activa y su MAC en Windows mediante ipconfig /all."""
    texto_salida: str = ""
    try:
        # Se pasa como lista de argumentos (sin shell).
        proceso = subprocess.run(
            ["ipconfig", "/all"],
            capture_output=True,
            text=True,
            encoding="oem",
            errors="ignore",
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        proceso = None

    if proceso is not None and proceso.returncode == 0:
        nombre_actual: str = ""
        mac_actual: str = ""
        con_puerta_enlace: bool = False
        es_loopback: bool = False

        red_defecto_nombre: str = ""
        red_defecto_mac: str = ""
        red_activa_nombre: str = ""
        red_activa_mac: str = ""

        for linea in proceso.stdout.splitlines():
            linea_limpia: str = linea.strip()
            es_titulo: bool = (
                linea_limpia != ""
                and not linea.startswith(" ")
                and not linea.startswith("\t")
                and linea_limpia.endswith(":")
            )
            if es_titulo:
                if nombre_actual != "" and mac_actual != "" and not es_loopback:
                    if con_puerta_enlace and red_defecto_mac == "":
                        red_defecto_nombre = nombre_actual
                        red_defecto_mac = mac_actual
                    elif red_defecto_mac == "" and red_activa_mac == "":
                        red_activa_nombre = nombre_actual
                        red_activa_mac = mac_actual

                nombre_actual = linea_limpia[:-1].strip()
                mac_actual = ""
                con_puerta_enlace = False
                es_loopback = "loopback" in nombre_actual.lower()
            elif nombre_actual != "":
                linea_minus: str = linea_limpia.lower()
                if ("dirección física" in linea_minus or "physical address" in linea_minus) and ":" in linea_limpia:
                    valor: str = linea_limpia.split(":", 1)[1].strip()
                    mac_actual = limpiar_mac(valor)
                elif ("puerta de enlace predeterminada" in linea_minus or "default gateway" in linea_minus) and ":" in linea_limpia:
                    puerta: str = linea_limpia.split(":", 1)[1].strip()
                    if puerta != "" and puerta != "0.0.0.0":
                        con_puerta_enlace = True

        if nombre_actual != "" and mac_actual != "" and not es_loopback:
            if con_puerta_enlace and red_defecto_mac == "":
                red_defecto_nombre = nombre_actual
                red_defecto_mac = mac_actual
            elif red_defecto_mac == "" and red_activa_mac == "":
                red_activa_nombre = nombre_actual
                red_activa_mac = mac_actual

        if red_defecto_mac != "":
            texto_salida = f"Interfaz activa: {red_defecto_nombre}\nMAC: {red_defecto_mac}"
        elif red_activa_mac != "":
            texto_salida = f"Interfaz activa: {red_activa_nombre}\nMAC: {red_activa_mac}"

    return texto_salida


def obtener_mac_activa() -> str:
    """Devuelve la información de la interfaz activa y su MAC o un mensaje de error."""
    resultado: str = ""
    try:
        if sys.platform.startswith("linux"):
            resultado = obtener_mac_linux()
        elif sys.platform.startswith("win"):
            resultado = obtener_mac_windows()
    except Exception:
        resultado = ""

    if resultado == "":
        resultado = "[ERROR] No se ha encontrado ninguna tarjeta de red activa."
    return resultado


def comprobar_host(ip: str) -> bool:
    """Comprueba si un host responde a ping enviando 1 paquete con espera limitada."""
    sistema: str = platform.system().lower()
    responde: bool = False
    comando: list[str] = []
    espera_subproceso: float = 3.0

    if sistema == "windows":
        comando = ["ping", "-n", "1", "-w", "1000", ip]
        espera_subproceso = 3.0
    elif sistema == "linux":
        comando = ["ping", "-c", "1", "-W", "1", ip]
        espera_subproceso = 3.0

    if len(comando) > 0:
        try:
            # Argumentos pasados como lista, sin shell (por defecto shell=False).
            proceso = subprocess.run(
                comando,
                capture_output=True,
                text=True,
                encoding="oem" if sistema == "windows" else "utf-8",
                errors="ignore",
                timeout=espera_subproceso,
            )
            if proceso.returncode == 0:
                if sistema == "windows":
                    salida_minus: str = (proceso.stdout or "").lower()
                    responde = "ttl=" in salida_minus
                else:
                    responde = True
        except (OSError, subprocess.SubprocessError):
            responde = False

    return responde


def crear_parser() -> argparse.ArgumentParser:
    """Crea y configura el parser de argumentos CLI sin registrar opción de ayuda."""
    parser = argparse.ArgumentParser(
        prog="redtool.py",
        usage="redtool.py [-h] [-ping] [-ip DIRECCION] [-mac]",
        add_help=False,
        allow_abbrev=False,
    )
    parser.add_argument("-ip", metavar="DIRECCION", type=str)
    parser.add_argument("-mac", action="store_true")
    parser.add_argument("-ping", action="store_true")
    return parser


def validar_posicion_ping(argv: list[str]) -> tuple[bool, str]:
    """Comprueba si -ping se usa respetando su posición y sintaxis obligatorias."""
    es_valido: bool = True
    error_uso: str = ""

    if "-ping" in argv[1:]:
        if argv[1] != "-ping":
            es_valido = False
            error_uso = (
                "[ERROR] El modificador -ping debe ser el primer argumento: "
                "python redtool.py -ping -ip DIRECCION"
            )
        elif len(argv) < 4 or argv[2] != "-ip" or argv[3].startswith("-"):
            es_valido = False
            error_uso = "[ERROR] El modificador -ping debe ir seguido de -ip DIRECCION."

    return es_valido, error_uso


def main() -> None:
    """Punto de entrada principal del programa."""
    parser = crear_parser()

    if len(sys.argv) == 1:
        print("usage: redtool.py [-h] [-ping] [-ip DIRECCION] [-mac]")
        sys.exit(0)

    posicion_ok, mensaje_posicion = validar_posicion_ping(sys.argv)
    if not posicion_ok:
        print(mensaje_posicion)
        sys.exit(2)

    args = parser.parse_args()

    if args.ip is None and not args.mac and not args.ping:
        print("usage: redtool.py [-h] [-ping] [-ip DIRECCION] [-mac]")
        sys.exit(2)

    codigo_salida: int = 0
    mensajes: list[str] = []

    if args.ping:
        ip_valida, mensaje_ip = validar_ip(args.ip)
        mensajes.append(mensaje_ip)
        if not ip_valida:
            codigo_salida = 1
        else:
            host_activo: bool = comprobar_host(args.ip)
            if host_activo:
                mensajes.append(f"[OK] La máquina {args.ip} está presente en la red (responde al ping).")
            else:
                mensajes.append(
                    f"[ERROR] La máquina {args.ip} no responde: "
                    "no está presente en la red o bloquea el ping."
                )
                codigo_salida = CODIGO_PING_NO_RESPONDE

        if args.mac:
            mensaje_mac: str = obtener_mac_activa()
            mensajes.append(mensaje_mac)
            if mensaje_mac.startswith("[ERROR]") and codigo_salida == 0:
                codigo_salida = 1
    else:
        if args.ip is not None:
            ip_valida, mensaje_ip = validar_ip(args.ip)
            mensajes.append(mensaje_ip)
            if not ip_valida:
                codigo_salida = 1

        if args.mac:
            mensaje_mac = obtener_mac_activa()
            mensajes.append(mensaje_mac)
            if mensaje_mac.startswith("[ERROR]") and codigo_salida == 0:
                codigo_salida = 1

    for linea in mensajes:
        print(linea)

    sys.exit(codigo_salida)


if __name__ == "__main__":
    main()