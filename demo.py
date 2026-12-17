from datetime import date,timedelta
from pathlib import Path
import argparse
import secrets
from almacenamiento import abrir_existente, ruta_base, preparar_archivo, importar_demo_anterior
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

def agregar_agente(db):
    repo = Repositorio(db)
    correo = "agente@viajes.invalid"
    with repo.escritura():
        if repo.usuarios.correo_ocupado(correo):
            raise ValueError("El correo del agente ya está ocupado. No cambié la cuenta.")
        clave = secrets.token_urlsafe(12)
        sal = secrets.token_bytes(16)
        repo.alta("Agente", correo, sal, derivar(clave, sal), "agente")
    return {correo: clave}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--reiniciar",action="store_true")
    grupo.add_argument("--agregar-agente",action="store_true")
    args=parser.parse_args()
    try:
        importar_demo_anterior(Path(__file__).with_name("demo.db"))
        if args.agregar_agente:
            from contextlib import closing
            if not RUTA.exists():
                parser.error("Crea primero la demo con python demo.py.")
            with closing(abrir_existente(RUTA)) as db:
                cuentas = agregar_agente(db)
        elif RUTA.exists() and not args.reiniciar:
            parser.error("La demo ya existe. Cierra la aplicación y usa --reiniciar para regenerarla.")
        else:
            cuentas = preparar_archivo(RUTA, crear, reemplazar=args.reiniciar)
    except (PermissionError, ValueError) as error:
        parser.error(str(error))
    for correo,clave in cuentas.items():
        print(correo,clave)
