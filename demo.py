from datetime import date,timedelta
from pathlib import Path
import argparse
import secrets
from almacenamiento import ruta_base, preparar_archivo, importar_demo_anterior
from db import inicializar
from servicios import Servicios,derivar
from repositorios import Repositorio

RUTA = ruta_base(True)

def crear(db):
    inicializar(db)
    repo=Repositorio(db)
    cuentas={}
    for alias,rol in (("admin","administrador"),("ana","cliente"),("luis","cliente"),("agente","agente")):
        clave=secrets.token_urlsafe(12)
        correo=alias+"@viajes.invalid"
        sal=secrets.token_bytes(16)
        with repo.escritura():
            repo.alta(alias.title(),correo,sal,derivar(clave,sal),rol)
        cuentas[correo]=clave
    s=Servicios(repo)
    s.entrar("admin@viajes.invalid",cuentas["admin@viajes.invalid"])
    ids=[s.guardar_destino(n,c) for n,c in [("La Serena",30000),("Vicuña",20000),("Puerto Varas",45000),("Frutillar",25000)]]
    inicio=max(date(2027,1,10),date.today()+timedelta(days=1))
    for nombre,capacidad,ruta in [("Valle del Elqui",5,ids[:2]),("Lago Llanquihue",8,ids[2:])]:
        s.guardar_paquete(nombre,str(inicio),str(inicio+timedelta(days=2)),capacidad,ruta)
        inicio+=timedelta(days=7)
    return cuentas

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--reiniciar",action="store_true")
    args=parser.parse_args()
    try:
        importar_demo_anterior(Path(__file__).with_name("demo.db"))
        if RUTA.exists() and not args.reiniciar:
            parser.error("La demo ya existe. Cierra la aplicación y usa --reiniciar para regenerarla.")
        cuentas = preparar_archivo(RUTA, crear, reemplazar=args.reiniciar)
    except PermissionError as error:
        parser.error(str(error))
    for correo,clave in cuentas.items():
        print(correo,clave)
