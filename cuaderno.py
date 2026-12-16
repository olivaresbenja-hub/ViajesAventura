from datetime import date, timedelta

MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
DIAS = "Lun Mar Mié Jue Vie Sáb Dom".split()
CLAVES = "papel lado barra tinta suave acento boton sobre elegido linea tramo extremo".split()
TEMAS = {
    "Dia": dict(zip(CLAVES, "#faf5e8 #ebe9d9 #fffdf4 #133b38 #40625b #9d3b20 #194f45 #fffbef #d9dfca #b3beac #e7c6a9 #883119".split())),
    "Noche": dict(zip(CLAVES, "#152c33 #10262d #0c2026 #faf6e8 #b6ceca #c7e8b2 #c7e8b2 #10282e #243f47 #45636b #36584e #c7e8b2".split())),
}


def tema_local(hora):
    return "Dia" if 7 <= hora < 19 else "Noche"


def mes(d):
    return f"{MESES[d.month-1]} de {d.year}"


def fechas(v):
    return date.fromisoformat(v["inicio"]), date.fromisoformat(v["fin"])


def rango(a, b):
    def corta(d):
        return f"{d.day} {MESES[d.month-1][:3]}"
    if a == b:
        return f"{corta(a)} {a.year}"
    inicio = str(a.day) if (a.year,a.month) == (b.year,b.month) else corta(a)
    if a.year != b.year:
        inicio += f" {a.year}"
    return f"{inicio} – {corta(b)} {b.year}"


def semana(a, b):
    # Para viajes largos se mantienen visibles ambos extremos.
    noches = (b-a).days
    if noches > 6:
        return [a, a+timedelta(1), a+timedelta(2), None, b-timedelta(2), b-timedelta(1), b]
    primero = max(1, min(a.toordinal() - (6-noches)//2, date.max.toordinal()-6))
    return [date.fromordinal(primero+i) for i in range(7)]


def ocupacion(inicio, fin, base):
    desde = max(0, (inicio-base).days)
    hasta = min(13, (fin-base).days)
    if desde <= hasta:
        return desde, hasta-desde+1


def plazas(n):
    return "1 plaza libre" if n == 1 else f"{n} plazas libres" if n else "Agotado"
