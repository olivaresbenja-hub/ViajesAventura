from contextlib import closing
from demo import RUTA
from db import conectar, migrar
from repositorios import Repositorio
from servicios import Servicios
from ui import Aplicacion,ventana

if __name__=="__main__":
    if not RUTA.exists():
        raise SystemExit("Primero ejecuta python demo.py y guarda las claves temporales.")
    with closing(conectar(RUTA)) as db:
        migrar(db)
        root=ventana()
        app=Aplicacion(root,Servicios(Repositorio(db)))
        root.mainloop()
