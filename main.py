from contextlib import closing
from demo import RUTA
from almacenamiento import abrir_existente, importar_demo_anterior
from pathlib import Path
from repositorios import Repositorio
from servicios import Servicios
from ui import Aplicacion,ventana

if __name__=="__main__":
    importar_demo_anterior(Path(__file__).with_name("demo.db"))
    if not RUTA.exists():
        raise SystemExit("Primero ejecuta python demo.py y guarda las claves temporales.")
    with closing(abrir_existente(RUTA)) as db:
        root=ventana()
        app=Aplicacion(root,Servicios(Repositorio(db)))
        root.mainloop()
