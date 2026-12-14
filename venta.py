import tkinter as tk
from tkinter import ttk, messagebox
from conexion import conectar

COLOR_FONDO = "#0f0f1a"
COLOR_TARJETA = "#1a1a2e"
COLOR_ACENTO = "#6c5ce7"
COLOR_ACENTO_HOVER = "#5a4bd6"
COLOR_TEXTO = "#ffffff"
COLOR_SUBTEXTO = "#9090a8"
COLOR_INPUT = "#252540"
COLOR_VERDE = "#00c896"
COLOR_ROJO = "#ff5c5c"
COLOR_NARANJA = "#ffa63d"


def abrir_venta(id_usuario):
    ventana = tk.Toplevel()
    ventana.title("Punto de Venta - InvenSys")
    ventana.attributes("-fullscreen", True)
    ventana.configure(bg=COLOR_FONDO)
    ventana.bind("<Escape>", lambda e: ventana.destroy())

    estilo = ttk.Style()
    estilo.theme_use("clam")
    estilo.configure("Treeview", background=COLOR_TARJETA, fieldbackground=COLOR_TARJETA,
                     foreground=COLOR_TEXTO, rowheight=32, font=("Segoe UI", 10), borderwidth=0)
    estilo.configure("Treeview.Heading", background=COLOR_INPUT, foreground=COLOR_TEXTO,
                     font=("Segoe UI", 10, "bold"), borderwidth=0)
    estilo.map("Treeview", background=[("selected", COLOR_ACENTO)])

    # ---------- HEADER ----------
    header = tk.Frame(ventana, bg=COLOR_FONDO)
    header.pack(fill="x", padx=40, pady=(25, 10))
    tk.Label(header, text="🛒 Punto de Venta", font=("Segoe UI", 22, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
    tk.Button(header, text="✕ Cerrar", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=15, pady=6, command=ventana.destroy).pack(side="right")

    cuerpo = tk.Frame(ventana, bg=COLOR_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=40, pady=10)

    # ---------- COLUMNA IZQUIERDA: CATÁLOGO ----------
    izquierda = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=20, pady=20)
    izquierda.pack(side="left", fill="both", expand=True, padx=(0, 15))

    tk.Label(izquierda, text="Catálogo de productos", font=("Segoe UI", 13, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(anchor="w")

    buscador_frame = tk.Frame(izquierda, bg=COLOR_TARJETA)
    buscador_frame.pack(fill="x", pady=(10, 12))
    entry_buscar = tk.Entry(buscador_frame, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                            insertbackground=COLOR_TEXTO, relief="flat")
    entry_buscar.pack(fill="x", ipady=8)
    entry_buscar.insert(0, "Buscar producto...")
    entry_buscar.bind("<FocusIn>", lambda e: entry_buscar.delete(0, "end") if entry_buscar.get() == "Buscar producto..." else None)

    tabla_frame = tk.Frame(izquierda, bg=COLOR_TARJETA)
    tabla_frame.pack(fill="both", expand=True)

    tabla = ttk.Treeview(tabla_frame, columns=("id", "nombre", "categoria", "precio", "stock"), show="headings", height=15)
    tabla.heading("id", text="ID")
    tabla.heading("nombre", text="Producto")
    tabla.heading("categoria", text="Categoría")
    tabla.heading("precio", text="Precio")
    tabla.heading("stock", text="Stock")
    tabla.column("id", width=45, anchor="center")
    tabla.column("nombre", width=220, anchor="w")
    tabla.column("categoria", width=130, anchor="w")
    tabla.column("precio", width=95, anchor="e")
    tabla.column("stock", width=70, anchor="center")

    scroll_cat = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scroll_cat.set)
    scroll_cat.pack(side="right", fill="y")
    tabla.pack(fill="both", expand=True)

    tabla.tag_configure("agotado", foreground="#777790")
    tabla.tag_configure("bajo", foreground=COLOR_ROJO)
    tabla.tag_configure("ok", foreground=COLOR_TEXTO)

    # Barra inferior izquierda: seleccionar cantidad y agregar al carrito
    barra_agregar = tk.Frame(izquierda, bg=COLOR_TARJETA)
    barra_agregar.pack(fill="x", pady=(15, 0))

    label_sel_info = tk.Label(barra_agregar, text="Selecciona un producto del catálogo", font=("Segoe UI", 10),
                              bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO)
    label_sel_info.pack(side="left")

    btn_agregar_carrito = tk.Button(barra_agregar, text="➕ AGREGAR AL CARRITO", font=("Segoe UI", 10, "bold"),
                                    bg=COLOR_ACENTO, fg=COLOR_TEXTO, relief="flat", padx=16, pady=8, cursor="hand2")
    btn_agregar_carrito.pack(side="right")

    entry_cant_agregar = tk.Entry(barra_agregar, font=("Segoe UI", 11, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                                  insertbackground=COLOR_TEXTO, relief="flat", width=6, justify="center")
    entry_cant_agregar.insert(0, "1")
    entry_cant_agregar.pack(side="right", padx=10, ipady=6)

    tk.Label(barra_agregar, text="Cantidad:", font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(side="right")

    catalogo_cache = {}

    def cargar_productos(filtro=""):
        tabla.delete(*tabla.get_children())
        catalogo_cache.clear()
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.id_producto, p.nombre, COALESCE(c.nombre, 'Sin categoría'),
                   p.precio_venta, p.stock, p.stock_minimo
            FROM productos p
            LEFT JOIN categorias c ON p.id_categoria = c.id_categoria
            WHERE p.nombre ILIKE %s OR CAST(p.id_producto AS TEXT) = %s
            ORDER BY p.nombre
        """, (f"%{filtro}%", filtro.strip()))
        productos_data = cursor.fetchall()
        cursor.close()
        conn.close()

        for id_p, nombre, cat, precio, stock, stock_min in productos_data:
            catalogo_cache[id_p] = {
                "id": id_p,
                "nombre": nombre,
                "precio": float(precio),
                "stock": int(stock),
                "stock_minimo": int(stock_min)
            }
            if stock <= 0:
                tag = "agotado"
            elif stock <= stock_min:
                tag = "bajo"
            else:
                tag = "ok"
            tabla.insert("", "end", values=(id_p, nombre, cat, f"${float(precio):.2f}", stock), tags=(tag,))

    def filtrar(event=None):
        texto = entry_buscar.get()
        if texto == "Buscar producto...":
            texto = ""
        cargar_productos(texto)

    entry_buscar.bind("<KeyRelease>", filtrar)
    cargar_productos()

    def al_seleccionar_catalogo(event=None):
        sel = tabla.focus()
        if not sel:
            return
        id_p = int(tabla.item(sel, "values")[0])
        prod = catalogo_cache.get(id_p)
        if prod:
            label_sel_info.config(
                text=f"✔ {prod['nombre']}  |  ${prod['precio']:.2f}  |  Disp: {prod['stock']}",
                fg=COLOR_VERDE if prod["stock"] > 0 else COLOR_ROJO
            )

    tabla.bind("<<TreeviewSelect>>", al_seleccionar_catalogo)

    # ---------- COLUMNA DERECHA: CARRITO MULTIPRODUCTO ----------
    derecha = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=22, pady=20, width=480)
    derecha.pack(side="right", fill="y")
    derecha.pack_propagate(False)

    top_carrito = tk.Frame(derecha, bg=COLOR_TARJETA)
    top_carrito.pack(fill="x")
    tk.Label(top_carrito, text="🧾 Carrito de venta", font=("Segoe UI", 13, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(side="left")
    label_items_count = tk.Label(top_carrito, text="0 artículo(s)", font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO)
    label_items_count.pack(side="right")

    # Selección de cliente
    cliente_frame = tk.Frame(derecha, bg=COLOR_TARJETA)
    cliente_frame.pack(fill="x", pady=(10, 10))
    tk.Label(cliente_frame, text="CLIENTE:", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(side="left", padx=(0, 8))

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id_cliente, nombre FROM clientes ORDER BY nombre")
    clientes_lista = cursor.fetchall()
    cursor.close()
    conn.close()

    clientes_map = {"Público general": None}
    for id_c, nom_c in clientes_lista:
        clientes_map[f"{nom_c} (#{id_c})"] = id_c

    cliente_var = tk.StringVar(value="Público general")
    menu_cliente = tk.OptionMenu(cliente_frame, cliente_var, *clientes_map.keys())
    menu_cliente.config(font=("Segoe UI", 9), bg=COLOR_INPUT, fg=COLOR_TEXTO, relief="flat", anchor="w")
    menu_cliente.pack(side="left", fill="x", expand=True)

    # Tabla del carrito
    carrito_frame = tk.Frame(derecha, bg=COLOR_TARJETA)
    carrito_frame.pack(fill="both", expand=True, pady=(5, 8))

    tabla_carrito = ttk.Treeview(carrito_frame, columns=("id", "producto", "cant", "precio", "subtotal"), show="headings", height=9)
    tabla_carrito.heading("id", text="ID")
    tabla_carrito.heading("producto", text="Producto")
    tabla_carrito.heading("cant", text="Cant.")
    tabla_carrito.heading("precio", text="P. Unit.")
    tabla_carrito.heading("subtotal", text="Subtotal")
    tabla_carrito.column("id", width=35, anchor="center")
    tabla_carrito.column("producto", width=165, anchor="w")
    tabla_carrito.column("cant", width=50, anchor="center")
    tabla_carrito.column("precio", width=75, anchor="e")
    tabla_carrito.column("subtotal", width=85, anchor="e")
    tabla_carrito.pack(fill="both", expand=True)

    # Botones de edición rápida del carrito
    ctrl_carrito = tk.Frame(derecha, bg=COLOR_TARJETA)
    ctrl_carrito.pack(fill="x", pady=(0, 8))

    # Estructura: {id_producto: {"nombre": str, "precio": float, "cantidad": int, "stock": int}}
    carrito = {}

    def calcular_cambio(*args):
        total = sum(item["precio"] * item["cantidad"] for item in carrito.values())
        texto_pago = entry_pago.get().strip()
        if not texto_pago:
            label_cambio.config(text="Cambio: $0.00", fg=COLOR_SUBTEXTO)
            return
        try:
            pago = float(texto_pago)
            cambio = pago - total
            if cambio < 0:
                label_cambio.config(text=f"Faltan: ${abs(cambio):.2f}", fg=COLOR_ROJO)
            else:
                label_cambio.config(text=f"Cambio: ${cambio:.2f}", fg=COLOR_VERDE)
        except ValueError:
            label_cambio.config(text="Pago inválido", fg=COLOR_ROJO)

    def refrescar_carrito():
        tabla_carrito.delete(*tabla_carrito.get_children())
        total = 0.0
        total_unidades = 0
        for id_p, item in carrito.items():
            sub = item["precio"] * item["cantidad"]
            total += sub
            total_unidades += item["cantidad"]
            tabla_carrito.insert(
                "",
                "end",
                values=(id_p, item["nombre"], item["cantidad"], f"${item['precio']:.2f}", f"${sub:.2f}")
            )
        label_items_count.config(text=f"{total_unidades} unidad(es)")
        label_total.config(text=f"Total: ${total:.2f}")
        calcular_cambio()

    def agregar_al_carrito(event=None):
        sel = tabla.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un producto del catálogo", parent=ventana)
            return
        id_p = int(tabla.item(sel, "values")[0])
        prod = catalogo_cache.get(id_p)
        if not prod:
            return

        try:
            cantidad = int(entry_cant_agregar.get())
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingresa una cantidad entera mayor a 0", parent=ventana)
            return

        ya_en_carrito = carrito[id_p]["cantidad"] if id_p in carrito else 0
        if ya_en_carrito + cantidad > prod["stock"]:
            messagebox.showerror(
                "Stock insuficiente",
                f"Solo hay {prod['stock']} unidad(es) disponible(s) de '{prod['nombre']}'.\nYa tienes {ya_en_carrito} en el carrito.",
                parent=ventana
            )
            return

        if id_p in carrito:
            carrito[id_p]["cantidad"] += cantidad
        else:
            carrito[id_p] = {
                "nombre": prod["nombre"],
                "precio": prod["precio"],
                "cantidad": cantidad,
                "stock": prod["stock"]
            }

        entry_cant_agregar.delete(0, "end")
        entry_cant_agregar.insert(0, "1")
        refrescar_carrito()

    btn_agregar_carrito.config(command=agregar_al_carrito)
    tabla.bind("<Double-1>", agregar_al_carrito)

    def modificar_cantidad_carrito(delta):
        sel = tabla_carrito.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un artículo del carrito", parent=ventana)
            return
        id_p = int(tabla_carrito.item(sel, "values")[0])
        if id_p not in carrito:
            return
        nueva = carrito[id_p]["cantidad"] + delta
        if nueva <= 0:
            del carrito[id_p]
        elif nueva > carrito[id_p]["stock"]:
            messagebox.showwarning("Stock máximo", f"Stock disponible: {carrito[id_p]['stock']}", parent=ventana)
            return
        else:
            carrito[id_p]["cantidad"] = nueva
        refrescar_carrito()

    def quitar_del_carrito():
        sel = tabla_carrito.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un artículo del carrito", parent=ventana)
            return
        id_p = int(tabla_carrito.item(sel, "values")[0])
        carrito.pop(id_p, None)
        refrescar_carrito()

    def vaciar_carrito():
        if carrito and messagebox.askyesno("Vaciar carrito", "¿Quitar todos los productos del carrito?", parent=ventana):
            carrito.clear()
            refrescar_carrito()

    tk.Button(ctrl_carrito, text="➕1", font=("Segoe UI", 9, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
              relief="flat", padx=10, pady=5, cursor="hand2", command=lambda: modificar_cantidad_carrito(1)).pack(side="left", padx=(0, 5))
    tk.Button(ctrl_carrito, text="➖1", font=("Segoe UI", 9, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
              relief="flat", padx=10, pady=5, cursor="hand2", command=lambda: modificar_cantidad_carrito(-1)).pack(side="left", padx=(0, 5))
    tk.Button(ctrl_carrito, text="🗑️ Quitar", font=("Segoe UI", 9, "bold"), bg=COLOR_INPUT, fg=COLOR_ROJO,
              relief="flat", padx=10, pady=5, cursor="hand2", command=quitar_del_carrito).pack(side="left", padx=(0, 5))
    tk.Button(ctrl_carrito, text="Limpiar", font=("Segoe UI", 9), bg=COLOR_INPUT, fg=COLOR_SUBTEXTO,
              relief="flat", padx=10, pady=5, cursor="hand2", command=vaciar_carrito).pack(side="right")

    tk.Frame(derecha, bg="#2a2a45", height=1).pack(fill="x", pady=8)

    # Total y pago en efectivo
    label_total = tk.Label(derecha, text="Total: $0.00", font=("Segoe UI", 22, "bold"), bg=COLOR_TARJETA, fg=COLOR_VERDE)
    label_total.pack(anchor="w")

    pago_frame = tk.Frame(derecha, bg=COLOR_TARJETA)
    pago_frame.pack(fill="x", pady=(8, 12))
    tk.Label(pago_frame, text="Efectivo recibido ($):", font=("Segoe UI", 9, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(side="left")
    entry_pago = tk.Entry(pago_frame, font=("Segoe UI", 11, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                          insertbackground=COLOR_TEXTO, relief="flat", width=11, justify="right")
    entry_pago.pack(side="left", padx=8, ipady=4)
    entry_pago.bind("<KeyRelease>", calcular_cambio)

    label_cambio = tk.Label(pago_frame, text="Cambio: $0.00", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO)
    label_cambio.pack(side="right")

    def confirmar_venta():
        if not carrito:
            messagebox.showwarning("Carrito vacío", "Agrega al menos un producto al carrito antes de cobrar", parent=ventana)
            return

        total_venta = sum(item["precio"] * item["cantidad"] for item in carrito.values())
        texto_pago = entry_pago.get().strip()
        if texto_pago:
            try:
                pago = float(texto_pago)
                if pago < total_venta:
                    messagebox.showwarning("Pago insuficiente", f"El efectivo recibido (${pago:.2f}) es menor al total (${total_venta:.2f})", parent=ventana)
                    return
            except ValueError:
                messagebox.showerror("Error", "Monto de efectivo recibido inválido", parent=ventana)
                return

        id_cliente = clientes_map.get(cliente_var.get())

        conn = conectar()
        cursor = conn.cursor()
        try:
            # 1. Bloquear y verificar stock real en BD dentro de la transacción
            for id_p, item in carrito.items():
                cursor.execute("SELECT stock, nombre FROM productos WHERE id_producto = %s FOR UPDATE", (id_p,))
                fila = cursor.fetchone()
                if not fila:
                    raise ValueError(f"El producto ID {id_p} ya no existe.")
                stock_actual, nombre_bd = fila
                if item["cantidad"] > stock_actual:
                    raise ValueError(f"Stock insuficiente para '{nombre_bd}'. Disponible: {stock_actual}")

            # 2. Insertar cabecera de venta
            cursor.execute(
                "INSERT INTO ventas (id_usuario, id_cliente, total) VALUES (%s, %s, %s) RETURNING id_venta",
                (id_usuario, id_cliente, total_venta)
            )
            id_venta = cursor.fetchone()[0]

            # 3. Insertar detalle, descontar stock y registrar movimiento por cada producto
            resumen_lineas = []
            for id_p, item in carrito.items():
                cant = item["cantidad"]
                precio = item["precio"]
                sub = precio * cant

                cursor.execute(
                    """INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (id_venta, id_p, cant, precio, sub)
                )

                cursor.execute(
                    "UPDATE productos SET stock = stock - %s WHERE id_producto = %s",
                    (cant, id_p)
                )

                cursor.execute(
                    """INSERT INTO movimientos_inventario (id_producto, tipo_movimiento, cantidad, motivo, id_usuario)
                       VALUES (%s, 'salida', %s, %s, %s)""",
                    (id_p, cant, f"Venta #{id_venta}", id_usuario)
                )
                resumen_lineas.append(f"• {item['nombre']} x{cant} = ${sub:.2f}")

            conn.commit()

            detalle_ticket = "\n".join(resumen_lineas)
            msg_cambio = ""
            if texto_pago:
                cambio = float(texto_pago) - total_venta
                msg_cambio = f"\nEfectivo: ${float(texto_pago):.2f}  |  Cambio: ${cambio:.2f}"

            messagebox.showinfo(
                f"Venta #{id_venta} registrada",
                f"{detalle_ticket}\n\nTotal cobrado: ${total_venta:.2f}{msg_cambio}",
                parent=ventana
            )

            carrito.clear()
            entry_pago.delete(0, "end")
            cliente_var.set("Público general")
            refrescar_carrito()
            filtrar()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error en venta", f"No se pudo completar la venta:\n{e}", parent=ventana)
        finally:
            cursor.close()
            conn.close()

    boton = tk.Button(derecha, text="CONFIRMAR Y COBRAR VENTA", font=("Segoe UI", 12, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                      relief="flat", pady=13, cursor="hand2", command=confirmar_venta)
    boton.pack(fill="x", side="bottom")
    boton.bind("<Enter>", lambda e: boton.config(bg=COLOR_ACENTO_HOVER))
    boton.bind("<Leave>", lambda e: boton.config(bg=COLOR_ACENTO))

    return ventana
