"""Este módulo comprueba si la direccion ip del usuario receptor es válida y en caso afirmativo, manda un mensaje."""
import redtool 
import argparse
import os
import platform
import subprocess
import sys
import socket



def leer_mensaje() -> str:

    mensaje = sys.argv[0]
    return mensaje


def main():

    alfonso_ip:str = ("172.16.129.119")

    #Comprobaciones
    redtool.formato_ip(alfonso_ip)
    redtool.validar_ip(alfonso_ip)
    redtool.comprobar_host(alfonso_ip)

    #Entrada 2
    mensaje:str = leer_mensaje()

    crear_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    asociar_socket = crear_socket.bind((alfonso_ip, 5000))
    escuchar = crear_socket.listen(1)
    conn, addr = crear_socket.accept()
    conn.sendall(mensaje)


if __name__ == "__main__":
    """Ejecuta el módulo"""
    main()

else:
    print("módulo importado")