"""El programa te dice si una ip es válida o no. Además, te da el nombre de la tarjeta de red activa y su dirección MAC. Puedes decidir si quieres que te devuelva una, otra o las dos."""
# Marcos Martin Reinon
import sys

def comprobar_ip(dar_ip:str) -> bool:

    resultado:bool = False

    if dar_ip[0] == "-" and dar_ip[1] == "i" and dar_ip[2] == "p":
        resultado = True
    return resultado

def formato_ip(ip:str) -> str:

    if len(ip) == 1:
        error:str = f"[ERROR] La IP {ip} no es válida: debe tener 4 octetos separados por puntos y tiene 1."
        return error
    elif len(ip) == 2:
        error:str = f"[ERROR] La IP {ip} no es válida: debe tener 4 octetos separados por puntos y tiene 2."
        return error
    
    elif len(ip) == 3:
        error:str = f"[ERROR] La IP {ip} no es válida: debe tener 4 octetos separados por puntos y tiene 3."
        return error
    
    elif len(ip) > 4:
        error:str = f"[ERROR] La IP {ip} no es válida: debe tener 4 octetos separados por puntos y tiene n, siendo n > 4."
        return error

    if ip[0] == "":
        error:str = f"[ERROR] La IP {ip} no es válida: el octeto 1 está vacío."
        return error

    elif ip[1] == "":
        error:str = f"[ERROR] La IP {ip} no es válida: el octeto 2 está vacío."
        return error

    elif ip[2] == "":
        error:str = f"[ERROR] La IP {ip} no es válida: el octeto 3 está vacío."
        return error

    elif ip[3] == "":
        error:str = f"[ERROR] La IP {ip} no es válida: el octeto 4 está vacío."
        return error
    
    for numero in ip:
        int(numero)
        if ip[0] < 0 or ip[0] > 255:
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 1 {ip[0]} está fuera del rango 0-255."
            return error
        
        elif ip[1] < 0 or ip[1] > 255:
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 2 {ip[1]} está fuera del rango 0-255."
            return error

        elif ip[2] < 0 or ip[2] > 255:
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 3 {ip[2]} está fuera del rango 0-255."
            return error

        elif ip[3] < 0 or ip[3] > 255:
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 4 {ip[3]} está fuera del rango 0-255."
            return error

    for numero in ip[0]:
        if ip[0][0] == "0" and (ip[0][1] != "0" or ip[0][2] != "0" or ip[0][3] != "0"):
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 1 {ip[0]} tiene ceros a la izquierda."    
            return error
        elif ip[0][1] == "0" and (ip[0][2] != "0" or ip[0][3] != "0"):
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 1 {ip[0]} tiene ceros a la izquierda."    
            return error
        elif ip[0][2] == "0" and ip[0][3] != "0":
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 2 {ip[0]} tiene ceros a la izquierda."    
            return error

    for numero in ip[1]:
        if ip[1][0] == "0" and (ip[1][1] != "0" or ip[1][2] != "0" or ip[1][3] != "0"):
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 2 {ip[1]} tiene ceros a la izquierda."    
            return error
        elif ip[1][1] == "0" and (ip[1][2] != "0" or ip[1][3] != "0"):
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 2 {ip[1]} tiene ceros a la izquierda."    
            return error
        elif ip[1][2] == "0" and ip[1][3] != "0":
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 2 {ip[1]} tiene ceros a la izquierda."    
            return error

    for numero in ip[2]:
        if ip[2][0] == "0" and (ip[2][1] != "0" or ip[2][2] != "0" or ip[2][3] != "0"):
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 3 {ip[2]} tiene ceros a la izquierda."    
            return error
        elif ip[2][1] == "0" and (ip[2][2] != "0" or ip[2][3] != "0"):
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 3 {ip[2]} tiene ceros a la izquierda."    
            return error
        elif ip[2][2] == "0" and ip[2][3] != "0":
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 3 {ip[2]} tiene ceros a la izquierda."    
            return error

    for numero in ip[3]:
        if ip[3][0] == "0" and (ip[3][1] != "0" or ip[3][2] != "0" or ip[3][3] != "0"):
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 4 {ip[3]} tiene ceros a la izquierda."    
            return error
        elif ip[3][1] == "0" and (ip[3][2] != "0" or ip[3][3] != "0"):
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 4 {ip[3]} tiene ceros a la izquierda."    
            return error
        elif ip[3][2] == "0" and ip[3][3] != "0":
            error:str = f"[ERROR] La IP {ip} no es válida: el octeto 4 {ip[3]} tiene ceros a la izquierda."    
            return error
  
    for numero in ip[0]:
        try:
            int(numero)
            raise ValueError(f"[ERROR] La IP {ip} no es válida: el octeto 1 {numero} no es un número.")
        except ValueError as e:
            return e

    for numero in ip[1]:
        try:
            int(numero)
            raise ValueError(f"[ERROR] La IP {ip} no es válida: el octeto 2 {numero} no es un número.")
        except ValueError as e:
            return e 

    for numero in ip[2]:
        try:
            int(numero)
            raise ValueError(f"[ERROR] La IP {ip} no es válida: el octeto 3 {numero} no es un número.")
        except ValueError as e:
            return e

    for numero in ip[3]:
        try:
            int(numero)
            raise ValueError(f"[ERROR] La IP {ip} no es válida: el octeto 4 {numero} no es un número.")
        except ValueError as e:
            return e
        
    return ip

def main():

    if len(sys.argv) != 3 and len(sys.argv) != 4 and len(sys.argv) != 1:
        print("número de argumentos no válido", file=sys.stderr)
        return

    #Entrada
    dar_ip:str = sys.argv[1]
    ip:str = sys.argv[2].split(".")

    #Asignar funciones

    argv1:bool = comprobar_ip(dar_ip)
    argv2:str = formato_ip(ip)

    #Salida
    if len(sys.argv) == 1:
        print("Para comprobar si una ip es válida, introduce -ip (xxxx.xxxx.xxxx.xxxx) como argumento. Para obtener el nombre de la tarjeta de red activa y su dirección MAC, introduce -mac como argumento.")
    
    if argv1 == False:
        print("Formato incorrecto")
    else:
        print(argv2)

if __name__ == "__main__":
    """Ejecuta el programa"""
    main()