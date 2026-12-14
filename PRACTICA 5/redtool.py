"""El programa te dice si una ip es válida o no. Además, te da el nombre de la tarjeta de red activa y su dirección MAC. Puedes decidir si quieres que te devuelva una, otra o las dos."""
# Marcos Martin Reinon
import os
import subprocess
import sys
import argparse


def formato_ip(ip:list[str]) -> str:

    error_encontrado: bool = False
    cadena_ip:str = ""
    for numero in ip:
        cadena_ip += "." + numero 

    mensaje: str = f"[OK] La IP {cadena_ip[1:]} es válida."

    # 1. Comprobar octetos vacíos
    if not error_encontrado:
        posicion: int = 1
        for octeto in ip:
            if not error_encontrado and octeto == "":
                error_encontrado = True
                mensaje = f"[ERROR] La IP {cadena_ip[1:]} no es válida: el octeto {posicion} está vacío."
            posicion += 1

    # 2. Comprobar que cada octeto es un número entero
    if not error_encontrado:
        posicion = 1
        for octeto in ip:
            if not error_encontrado:
                try:
                    int(octeto)
                except ValueError:
                    error_encontrado = True
                    mensaje = f"[ERROR] La IP {cadena_ip[1:]} no es válida: el octeto {posicion} ('{octeto}') no es un número."
            posicion += 1

    # 3. Comprobar ceros a la izquierda (ej. '01', '00', '001')
    if not error_encontrado:
        posicion = 1
        for octeto in ip:
            if not error_encontrado and len(octeto) > 1 and octeto[0] == "0":
                error_encontrado = True
                mensaje = f"[ERROR] La IP {cadena_ip[1:]} no es válida: el octeto {posicion} ('{octeto}') tiene ceros a la izquierda."
            posicion += 1

    # 4. Comprobar rango 0-255
    if not error_encontrado:
        posicion = 1
        for octeto in ip:
            if not error_encontrado:
                valor: int = int(octeto)
                if valor < 0 or valor > 255:
                    error_encontrado = True
                    mensaje = f"[ERROR] La IP {cadena_ip[1:]} no es válida: el octeto {posicion} ({valor}) está fuera del rango 0-255."
            posicion += 1

    return mensaje

def limpiar_mac(texto_mac: str) -> str:
    mac_sin_espacios = texto_mac.strip().upper().replace("-", ":")
    trozos = mac_sin_espacios.split(":")
    es_valida = len(trozos) == 6
    i = 0
    while i < len(trozos) and es_valida:
        parte = trozos[i]
        if len(parte) != 2:
            es_valida = False
        j = 0
        while j < len(parte) and es_valida:
            if parte[j] not in "0123456789ABCDEF":
                es_valida = False
            j += 1
        i += 1

    mac_formateada = ""
    if es_valida:
        mac_formateada = ":".join(trozos)
    return mac_formateada


def buscar_red_defecto_linux() -> str:
    red_defecto = ""
    fichero_rutas = "/proc/net/route"
    if os.path.exists(fichero_rutas):
        with open(fichero_rutas, "r", encoding="utf-8", errors="ignore") as f:
            filas = f.readlines()[1:]
        for fila in filas:
            columnas = fila.strip().split("\t")
            if len(columnas) >= 3 and red_defecto == "":
                nombre_red = columnas[0]
                destino = columnas[1]
                if destino == "00000000" and nombre_red != "lo":
                    red_defecto = nombre_red
    return red_defecto


def leer_mac_linux(nombre_red: str) -> str:
    mac_final = ""
    carpeta_redes = "/sys/class/net"
    if nombre_red != "" and nombre_red != "lo" and os.path.isdir(carpeta_redes):
        carpeta_red = os.path.join(carpeta_redes, nombre_red)
        archivo_hw = os.path.join(carpeta_red, "address")
        archivo_estado = os.path.join(carpeta_red, "operstate")
        estado = ""
        if os.path.exists(archivo_estado):
            with open(archivo_estado, "r", encoding="utf-8", errors="ignore") as f_estado:
                estado = f_estado.read().strip().lower()
        if estado != "down" and os.path.exists(archivo_hw):
            with open(archivo_hw, "r", encoding="utf-8", errors="ignore") as f_hw:
                mac_final = limpiar_mac(f_hw.read())
    return mac_final


def buscar_interfaz_linux() -> str:
    interfaz_elegida = buscar_red_defecto_linux()
    if interfaz_elegida != "" and leer_mac_linux(interfaz_elegida) == "":
        interfaz_elegida = ""

    carpeta_redes = "/sys/class/net"
    if interfaz_elegida == "" and os.path.isdir(carpeta_redes):
        for red in sorted(os.listdir(carpeta_redes)):
            if interfaz_elegida == "" and red != "lo":
                archivo_estado = os.path.join(carpeta_redes, red, "operstate")
                estado = ""
                if os.path.exists(archivo_estado):
                    with open(archivo_estado, "r", encoding="utf-8", errors="ignore") as f_estado:
                        estado = f_estado.read().strip().lower()
                if estado == "up" and leer_mac_linux(red) != "":
                    interfaz_elegida = red
    return interfaz_elegida


def obtener_mac_linux() -> str:
    texto_salida = ""
    interfaz = buscar_interfaz_linux()
    if interfaz != "":
        mac = leer_mac_linux(interfaz)
        if mac != "":
            texto_salida = f"Interfaz activa: {interfaz}\nMAC: {mac}"
    return texto_salida


def obtener_mac_windows() -> str:
    texto_salida = ""
    proceso = subprocess.run(
        ["ipconfig", "/all"],
        capture_output=True,
        text=True,
        encoding="oem",
        errors="ignore",
    )
    if proceso.returncode == 0:
        nombre_actual = ""
        mac_actual = ""
        con_puerta_enlace = False
        es_loopback = False

        red_defecto_nombre = ""
        red_defecto_mac = ""
        red_activa_nombre = ""
        red_activa_mac = ""

        for linea in proceso.stdout.splitlines():
            linea_limpia = linea.strip()
            es_titulo = (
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
                linea_minus = linea_limpia.lower()
                if ("dirección física" in linea_minus or "physical address" in linea_minus) and ":" in linea_limpia:
                    valor = linea_limpia.split(":", 1)[1].strip()
                    mac_actual = limpiar_mac(valor)
                elif ("puerta de enlace predeterminada" in linea_minus or "default gateway" in linea_minus) and ":" in linea_limpia:
                    puerta = linea_limpia.split(":", 1)[1].strip()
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
    resultado = ""
    if sys.platform.startswith("linux"):
        resultado = obtener_mac_linux()
    elif sys.platform.startswith("win"):
        resultado = obtener_mac_windows()

    if resultado == "":
        resultado = "[ERROR] No se ha encontrado ninguna tarjeta de red activa."
    return resultado


def main():

    parser = argparse.ArgumentParser(
        prog="redtool.py",
        usage="redtool.py [-h] [-ip DIRECCION] [-mac]",
        add_help=False,
        description="Validador de direcciones IPv4 y consulta de la dirección MAC de la tarjeta activa.",
    )
    parser.add_argument("-h", "--help", action="help", help="Muestra este mensaje de ayuda y sale.")
    parser.add_argument("-ip", metavar="DIRECCION", type=str, help="Dirección IPv4 a validar")
    parser.add_argument("-mac", action="store_true", help="Muestra el nombre de la interfaz activa y su dirección MAC")

    args = parser.parse_args()

    if args.ip is None and not args.mac:
        print("usage: redtool.py [-h] [-ip DIRECCION] [-mac]")
        sys.exit(2)

    codigo_salida = 0
    mensaje_ip = ""
    mensaje_mac = ""

    if args.ip is not None:
        octetos = args.ip.split(".")
        mensaje_ip = formato_ip(octetos)
        if not mensaje_ip.startswith("[OK]"):
            codigo_salida = 1

    if args.mac:
        mensaje_mac = obtener_mac_activa()
        if mensaje_mac.startswith("[ERROR]"):
            codigo_salida = 1

    if mensaje_ip != "":
        print(mensaje_ip)

    if mensaje_mac != "":
        print(mensaje_mac)

    sys.exit(codigo_salida)
        
if __name__ == "__main__":
    """Ejecuta el programa"""
    main()