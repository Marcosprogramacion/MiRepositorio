"""El programa te dice si una ip es válida o no. Además, te da el nombre de la tarjeta de red activa y su dirección MAC. Puedes decidir si quieres que te devuelva una, otra o las dos."""
# Marcos Martin Reinon
import sys

def comprobar_ip(dar_ip:str) -> bool:

    resultado:bool = False

    if dar_ip[0] == "-" and dar_ip[1] == "i" and dar_ip[2] == "p" and len(dar_ip) == 3:
        resultado = True
    return resultado

def formato_ip(ip:list[str],ip_texto:str) -> str:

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
                mensaje = f"[ERROR] La IP {ip_texto} no es válida: el octeto {posicion} está vacío."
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
                    mensaje = f"[ERROR] La IP {ip_texto} no es válida: el octeto {posicion} ('{octeto}') no es un número."
            posicion += 1

    # 3. Comprobar ceros a la izquierda (ej. '01', '00', '001')
    if not error_encontrado:
        posicion = 1
        for octeto in ip:
            if not error_encontrado and len(octeto) > 1 and octeto[0] == "0":
                error_encontrado = True
                mensaje = f"[ERROR] La IP {ip_texto} no es válida: el octeto {posicion} ('{octeto}') tiene ceros a la izquierda."
            posicion += 1

    # 4. Comprobar rango 0-255
    if not error_encontrado:
        posicion = 1
        for octeto in ip:
            if not error_encontrado:
                valor: int = int(octeto)
                if valor < 0 or valor > 255:
                    error_encontrado = True
                    mensaje = f"[ERROR] La IP {ip_texto} no es válida: el octeto {posicion} ({valor}) está fuera del rango 0-255."
            posicion += 1

    return mensaje

def main():

    if len(sys.argv) == 1:
        print("Para comprobar si una ip es válida, introduce -ip (xxxx.xxxx.xxxx.xxxx) como argumento. Para obtener el nombre de la tarjeta de red activa y su dirección MAC, introduce -mac como argumento.")
        return

    if len(sys.argv) != 3 and len(sys.argv) != 4 and len(sys.argv) != 1:
        print("número de argumentos no válido", file=sys.stderr)
        return

    #Entrada
    dar_ip:str = sys.argv[1]
    ip_texto: str = sys.argv[2]
    ip: list[str] = ip_texto.split(".")

    #Asignar funciones

    argv1:bool = comprobar_ip(dar_ip)
    argv2:str = formato_ip(ip,ip_texto)

    #Salida
    if argv1 == False:
        print("Formato incorrecto")
    else:
        print(argv2)
        

if __name__ == "__main__":
    """Ejecuta el programa"""
    main()