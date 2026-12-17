from cuaderno import fechas, rango, plazas


def dinero(valor):
    return "$" + f"{valor:,}".replace(",", ".")


class VistaAgente:
    def paneles(self, nombre):
        self.pagina(activa=nombre)
        zona = self.marco(self.body, padx=32, pady=24)
        zona.pack(fill="both", expand=True)
        zona.columnconfigure(0, weight=1)
        zona.columnconfigure(1, minsize=354)
        izq = self.marco(zona)
        izq.grid(row=0, column=0, sticky="new", padx=(0, 24))
        der = self.marco(zona, "barra", padx=24, pady=23)
        der.grid(row=0, column=1, sticky="new")
        return izq, der

    def paisaje_agente(self, zona, imagen, alto):
        marco = self.marco(zona, width=1, height=alto)
        marco.pack(fill="x", pady=16)
        marco.pack_propagate(False)
        self.arte(marco, imagen).pack(fill="both", expand=True)

    def nota_agente(self, zona, texto):
        self.rotulo(zona, texto, 15, "suave", wraplength=292, justify="left").pack(anchor="w", pady=9)

    def clientes(self, correo="", resultado=None, nueva=False):
        izq, der = self.paneles("Clientes")
        self.texto(izq, "Buscar cliente", 25, serif=True)
        self.texto(izq, "Busca por correo completo antes de crear una ficha.", 11, "suave")
        caja = self.marco(izq, "lado", padx=15, pady=15)
        caja.pack(fill="x", pady=18)
        campo = self.campo(caja, correo)
        campo.pack(side="left", fill="x", expand=True, ipady=7)

        def buscar():
            from aplicacion.autenticacion import correo_valido
            valor = campo.get().strip().lower()
            if not correo_valido(valor):
                raise ValueError("Escribe un correo completo.")
            self.clientes(valor, self.s.buscar_cliente(valor))

        self.boton(caja, "Buscar", buscar, "right", "editar")
        campo.bind("<Return>", lambda e: self.ejecutar(buscar))
        campo.focus_set()
        if resultado:
            self.texto(izq, "FICHA ENCONTRADA", 10, "acento")
            self.rotulo(izq, resultado["nombre"], 26, fuente="Georgia", wraplength=490).pack(anchor="w", pady=8)
            self.rotulo(izq, resultado["correo"], 15, "suave", wraplength=490).pack(anchor="w")
            def elegir():
                if campo.get().strip().lower() != resultado["correo"].lower():
                    raise ValueError("Vuelve a buscar antes de usar otra ficha.")
                self.usar_ficha(resultado)
            self.boton(self.fila(izq), "Usar esta ficha", elegir)
        elif correo:
            self.texto(izq, "No encontré una ficha disponible.", 13)
        self.paisaje_agente(izq, "Elqui", 170)
        self.texto(der, "ATENCIÓN EN AGENCIA", 10, "acento")
        if nueva or (correo and not resultado):
            self.texto(der, "Nueva ficha", 19, serif=True)
            self.nota_agente(der, "Registra al titular sin crear una cuenta ni pedirle una contraseña.")
            nombre = self.entrada(der, "Nombre completo")
            email = self.entrada(der, "Correo electrónico", correo)

            def guardar():
                self.s.crear_ficha(nombre.get(), email.get())
                self.usar_ficha(self.s.buscar_cliente(email.get()))

            self.boton(self.fila(der), "Guardar y continuar", guardar)
            nombre.focus_set()
        else:
            self.texto(der, "Antes de reservar", 18, serif=True)
            self.linea(der, 14)
            self.nota_agente(der, "Confirma el nombre y el correo con el titular. Si ya tiene una cuenta, la reserva aparecerá en su historial.")
            self.nota_agente(der, "Si es su primera visita, puedes crear una ficha sin contraseña.")
            self.boton(self.fila(der), "Nueva ficha", lambda: self.clientes(nueva=True), variante="editar")

    def usar_ficha(self, ficha):
        self.titular = ficha
        self.venta()

    def venta(self, viaje_id=None):
        if self.titular is None:
            return self.clientes()
        ficha = self.titular
        viajes = self.s.catalogo()
        izq, der = self.paneles("Nueva reserva")
        self.texto(izq, "Nueva reserva", 24, serif=True)
        caja = self.marco(izq, "lado", padx=14, pady=12)
        caja.pack(fill="x", pady=12)
        self.accion(caja, "Cambiar cliente", self.clientes, "enlace").pack(side="right")
        for clave in ("nombre","correo"):
            self.rotulo(caja, ficha[clave], 17 if clave=="nombre" else 14,
                        wraplength=330, justify="left").pack(anchor="w")
        if not viajes:
            self.texto(izq, "No hay salidas disponibles.")
            return
        v = next((x for x in viajes if x["id"] == viaje_id), viajes[0])
        self.rotulo(izq, v["nombre"], 28, fuente="Georgia", wraplength=480).pack(anchor="w")
        self.rotulo(izq, "  →  ".join(d["nombre"] for d in v["tramos"]), 16, "suave",
                    wraplength=484, justify="left").pack(anchor="w")
        arte = {"Valle del Elqui":"Elqui", "Lago Llanquihue":"Llanquihue"}.get(v["nombre"])
        if arte:
            self.paisaje_agente(izq, arte, 165)
        self.texto(izq, rango(*fechas(v)), 12)
        self.texto(izq, f"{plazas(v['libres'])}   ·   {dinero(v['precio_clp'])} por persona", 11, "suave")
        for otro in viajes:
            if otro is v:
                continue
            self.linea(izq, 12)
            fila = self.fila(izq)
            self.accion(fila, "Elegir →", lambda uid=otro["id"]: self.venta(uid), "editar").pack(side="right")
            self.rotulo(fila, otro["nombre"], 19, fuente="Georgia", wraplength=350).pack(anchor="w")
            self.rotulo(fila, f"{rango(*fechas(otro))}  ·  {dinero(otro['precio_clp'])}  ·  {plazas(otro['libres'])}", 14, "suave", wraplength=365).pack(anchor="w")
        self.texto(der, "VENTA ASISTIDA", 10, "acento")
        self.texto(der, "Resumen de reserva", 18, serif=True)
        self.linea(der, 14)
        self.nota_agente(der, ficha["nombre"])
        self.rotulo(der, v["nombre"], 18, wraplength=285, justify="left").pack(anchor="w")
        self.nota_agente(der, rango(*fechas(v)))
        if not v["libres"]:
            self.texto(der, "Sin cupos. Elige otra salida.")
            return
        controles = self.fila(der)
        self.rotulo(controles, "Plazas", 16).pack(side="left")
        num = self.rotulo(controles, "1", 17, width=5)
        def mover(delta):
            n = min(v["libres"], max(1, int(num["text"]) + delta))
            num.configure(text=str(n))
            for etiqueta, destino in lineas:
                etiqueta.configure(text=f"{n} × {dinero(destino['costo_clp'])}   {dinero(n*destino['costo_clp'])}")
            total.configure(text=dinero(n*v["precio_clp"]))
        self.accion(controles, "+", lambda:mover(1), "flecha").pack(side="right")
        num.pack(side="right")
        self.accion(controles, "−", lambda:mover(-1), "flecha").pack(side="right")
        lineas = []
        for d in v["tramos"]:
            f = self.fila(der)
            etiqueta = self.rotulo(f, tam=14, wraplength=165)
            etiqueta.pack(side="right")
            self.rotulo(f, d["nombre"], 14, "suave", wraplength=120).pack(side="left", pady=6)
            lineas.append((etiqueta,d))
        self.linea(der, 12)
        f = self.fila(der)
        self.rotulo(f, "Total", 17).pack(side="left")
        total = self.rotulo(f, tam=27, fuente="Georgia")
        total.pack(side="right")
        mover(0)
        self.nota_agente(der, "Revisa el titular y las fechas con el cliente antes de confirmar.")

        def confirmar():
            try:
                rid = self.s.vender(ficha, int(num["text"]), v)
            except ValueError:
                self.venta(v["id"])
                raise
            self.titular = None
            self.ventas(rid)

        self.boton(self.fila(der), "Confirmar reserva", confirmar)

    def ventas(self, seleccion=None):
        filas = self.s.mis_ventas()
        izq, der = self.paneles("Mis ventas")
        self.texto(izq, "Mis ventas", 25, serif=True)
        self.texto(izq, "Reservas registradas desde mi cuenta.", 11, "suave")
        if not filas:
            self.texto(der, "Aún no hay ventas.")
            self.boton(self.fila(der), "Buscar cliente", self.clientes)
            return
        actual = next((r for r in filas if r["id"] == seleccion), filas[0])
        for r in filas:
            caja = self.marco(izq, "elegido" if r is actual else "lado", padx=15, pady=14)
            caja.pack(fill="x", pady=7)
            self.accion(caja, "Ver detalle", lambda uid=r["id"]: self.ventas(uid), "editar").pack(side="right")
            self.rotulo(caja,f"Nº {r['id']:03}   ·   {r['titular']}",15,"suave",wraplength=360).pack(anchor="w")
            self.rotulo(caja,r["nombre"],21,fuente="Georgia",wraplength=360).pack(anchor="w")
            estado = "Cancelada por agencia" if r["estado"]=="agencia" else r["estado"].capitalize()
            self.rotulo(caja, f"{estado}   ·   {dinero(r['total_clp'])}", 15).pack(anchor="w")
        self.texto(der, f"RESERVA Nº {actual['id']:03}", 11, "acento")
        self.rotulo(der,actual["nombre"],23,fuente="Georgia",wraplength=288).pack(anchor="w")
        self.nota_agente(der, actual["titular"])
        cantidad = actual["plazas"]
        self.nota_agente(der, rango(*fechas(actual))+"   ·   "+("1 plaza" if cantidad == 1 else f"{cantidad} plazas"))
        for d in actual["detalle"]:
            self.nota_agente(der, f"{d['destino']}   × {actual['plazas']}     {dinero(d['tarifa'] * actual['plazas'])}")
        self.linea(der, 14)
        self.texto(der, "Total   "+dinero(actual["total_clp"]), 16, serif=True)
        if actual["estado"] == "confirmada":
            self.nota_agente(der, "Para una cancelación de agencia, indica el número de reserva al administrador.")
