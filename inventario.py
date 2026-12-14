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


def abrir_inventario(id_usuario=None, rol="admin"):
    ventana = tk.Toplevel()
    ventana.title("Inventario - InvenSys")
    ventana.attributes("-fullscreen", True)
    ventana.configure(bg=COLOR_FONDO)
    ventana.bind("<Escape>", lambda e: ventana.destroy())

    estilo = ttk.Style()
    estilo.theme_use("clam")
    estilo.configure("Treeview", background=COLOR_TARJETA, fieldbackground=COLOR_TARJETA,
                     foreground=COLOR_TEXTO, rowheight=34, font=("Segoe UI", 10), borderwidth=0)
    estilo.configure("Treeview.Heading", background=COLOR_INPUT, foreground=COLOR_TEXTO,
                     font=("Segoe UI", 10, "bold"), borderwidth=0)
    estilo.map("Treeview", background=[("selected", COLOR_ACENTO)])

    header = tk.Frame(ventana, bg=COLOR_FONDO)
    header.pack(fill="x", padx=40, pady=(25, 10))
    tk.Label(header, text="📋 Inventario", font=("Segoe UI", 22, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
    tk.Button(header, text="✕ Cerrar", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=15, pady=6, command=ventana.destroy).pack(side="right")

    # ---------- BARRA DE FILTROS ----------
    filtros = tk.Frame(ventana, bg=COLOR_FONDO)
    filtros.pack(fill="x", padx=40, pady=(0, 15))

    entry_buscar = tk.Entry(filtros, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                            insertbackground=COLOR_TEXTO, relief="flat", width=32)
    entry_buscar.insert(0, "Buscar producto...")
    entry_buscar.pack(side="left", ipady=8, padx=(0, 15))
    entry_buscar.bind("<FocusIn>", lambda e: entry_buscar.delete(0, "end") if entry_buscar.get() == "Buscar producto..." else None)

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id_categoria, nombre FROM categorias ORDER BY nombre")
    categorias = cursor.fetchall()
    cursor.close()
    conn.close()

    categoria_var = tk.StringVar(value="Todas las categorías")
    opciones_categoria = ["Todas las categorías"] + [c[1] for c in categorias]
    menu_categoria = tk.OptionMenu(filtros, categoria_var, *opciones_categoria)
    menu_categoria.config(font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO, relief="flat", width=20)
    menu_categoria.pack(side="left", ipady=4)

    solo_bajo_var = tk.BooleanVar(value=False)
    check_bajo = tk.Checkbutton(filtros, text="Solo bajo stock", variable=solo_bajo_var, font=("Segoe UI", 10),
                                bg=COLOR_FONDO, fg=COLOR_TEXTO, selectcolor=COLOR_TARJETA,
                                activebackground=COLOR_FONDO, activeforeground=COLOR_TEXTO)
    check_bajo.pack(side="left", padx=20)

    contador_label = tk.Label(filtros, text="", font=("Segoe UI", 10), bg=COLOR_FONDO, fg=COLOR_SUBTEXTO)
    contador_label.pack(side="right")

    # ---------- TABLA ----------
    tabla_frame = tk.Frame(ventana, bg=COLOR_TARJETA)
    tabla_frame.pack(fill="both", expand=True, padx=40, pady=(0, 15))

    columnas = ("id", "nombre", "categoria", "proveedor", "compra", "precio", "stock", "minimo", "estado")
    tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings")
    encabezados = ["ID", "Producto", "Categoría", "Proveedor", "P. Compra", "P. Venta", "Stock", "Mínimo", "Estado"]
    anchos = [50, 220, 140, 140, 95, 95, 75, 75, 120]
    for col, texto, ancho in zip(columnas, encabezados, anchos):
        tabla.heading(col, text=texto)
        tabla.column(col, width=ancho, anchor="center" if col != "nombre" else "w")

    scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    tabla.pack(fill="both", expand=True)

    tabla.tag_configure("bajo", foreground=COLOR_ROJO)
    tabla.tag_configure("normal", foreground=COLOR_TEXTO)

    productos_cache = {}

    def cargar_datos():
        tabla.delete(*tabla.get_children())
        productos_cache.clear()

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.id_producto, p.nombre, p.descripcion, c.nombre, pr.nombre,
                   p.precio_compra, p.precio_venta, p.stock, p.stock_minimo,
                   p.id_categoria, p.id_proveedor
            FROM productos p
            LEFT JOIN categorias c ON p.id_categoria = c.id_categoria
            LEFT JOIN proveedores pr ON p.id_proveedor = pr.id_proveedor
            ORDER BY p.nombre
        """)
        datos = cursor.fetchall()
        cursor.close()
        conn.close()

        texto_buscar = entry_buscar.get().lower()
        if texto_buscar == "buscar producto...":
            texto_buscar = ""
        categoria_filtro = categoria_var.get()
        solo_bajo = solo_bajo_var.get()

        contador = 0
        for row in datos:
            id_p, nombre, desc, categoria, proveedor, p_compra, p_venta, stock, minimo, id_cat, id_prov = row
            productos_cache[id_p] = {
                "id": id_p,
                "nombre": nombre,
                "descripcion": desc or "",
                "precio_compra": float(p_compra) if p_compra is not None else None,
                "precio_venta": float(p_venta),
                "stock": int(stock),
                "stock_minimo": int(minimo),
                "id_categoria": id_cat,
                "id_proveedor": id_prov
            }

            categoria_txt = categoria or "Sin categoría"
            proveedor_txt = proveedor or "Sin proveedor"
            bajo = stock <= minimo

            if texto_buscar and texto_buscar not in nombre.lower():
                continue
            if categoria_filtro != "Todas las categorías" and categoria_txt != categoria_filtro:
                continue
            if solo_bajo and not bajo:
                continue

            estado = "⚠ Bajo stock" if bajo else "✔ Normal"
            tag = "bajo" if bajo else "normal"
            compra_txt = f"${float(p_compra):.2f}" if p_compra is not None else "—"

            tabla.insert(
                "",
                "end",
                values=(id_p, nombre, categoria_txt, proveedor_txt, compra_txt, f"${float(p_venta):.2f}", stock, minimo, estado),
                tags=(tag,)
            )
            contador += 1

        contador_label.config(text=f"{contador} producto(s) encontrado(s)")

    entry_buscar.bind("<KeyRelease>", lambda e: cargar_datos())
    categoria_var.trace_add("write", lambda *a: cargar_datos())
    solo_bajo_var.trace_add("write", lambda *a: cargar_datos())

    boton_actualizar = tk.Button(filtros, text="🔄 Actualizar", font=("Segoe UI", 10, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                                 relief="flat", cursor="hand2", padx=15, pady=6, command=cargar_datos)
    boton_actualizar.pack(side="right", padx=15)

    # ---------- ACCIONES DE INVENTARIO (INFERIOR) ----------
    acciones_frame = tk.Frame(ventana, bg=COLOR_FONDO)
    acciones_frame.pack(fill="x", padx=40, pady=(0, 25))

    def abrir_ajuste_stock():
        sel = tabla.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un producto de la tabla", parent=ventana)
            return
        id_p = int(tabla.item(sel, "values")[0])
        prod = productos_cache[id_p]

        modal = tk.Toplevel(ventana)
        modal.title("Ajustar Stock")
        modal.configure(bg=COLOR_TARJETA)
        modal.geometry("420x390")
        modal.grab_set()

        tk.Label(modal, text="📦 Ajuste de Stock", font=("Segoe UI", 16, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(anchor="w", padx=30, pady=(25, 5))
        tk.Label(modal, text=f"{prod['nombre']} (Stock actual: {prod['stock']})", font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_VERDE).pack(anchor="w", padx=30, pady=(0, 15))

        tk.Label(modal, text="TIPO DE MOVIMIENTO", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", padx=30)
        tipo_var = tk.StringVar(value="entrada")
        frame_radio = tk.Frame(modal, bg=COLOR_TARJETA)
        frame_radio.pack(anchor="w", padx=30, pady=(5, 12))
        tk.Radiobutton(frame_radio, text="Entrada (+)", variable=tipo_var, value="entrada", font=("Segoe UI", 10),
                       bg=COLOR_TARJETA, fg=COLOR_TEXTO, selectcolor=COLOR_INPUT, activebackground=COLOR_TARJETA).pack(side="left", padx=(0, 15))
        tk.Radiobutton(frame_radio, text="Salida / Merma (-)", variable=tipo_var, value="salida", font=("Segoe UI", 10),
                       bg=COLOR_TARJETA, fg=COLOR_TEXTO, selectcolor=COLOR_INPUT, activebackground=COLOR_TARJETA).pack(side="left")

        tk.Label(modal, text="CANTIDAD *", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", padx=30)
        entry_cant = tk.Entry(modal, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat")
        entry_cant.pack(fill="x", padx=30, pady=(5, 12), ipady=7)
        entry_cant.focus()

        tk.Label(modal, text="MOTIVO *", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", padx=30)
        entry_motivo = tk.Entry(modal, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat")
        entry_motivo.insert(0, "Compra a proveedor")
        entry_motivo.pack(fill="x", padx=30, pady=(5, 20), ipady=7)

        def guardar_ajuste():
            try:
                cant = int(entry_cant.get())
                if cant <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "La cantidad debe ser un entero mayor a 0", parent=modal)
                return

            motivo = entry_motivo.get().strip() or "Ajuste manual"
            tipo = tipo_var.get()

            if tipo == "salida" and cant > prod["stock"]:
                messagebox.showerror("Stock insuficiente", f"No puedes descontar {cant}; stock actual: {prod['stock']}", parent=modal)
                return

            conn = conectar()
            cursor = conn.cursor()
            try:
                operador = "+" if tipo == "entrada" else "-"
                cursor.execute(f"UPDATE productos SET stock = stock {operador} %s WHERE id_producto = %s", (cant, id_p))
                cursor.execute(
                    """INSERT INTO movimientos_inventario (id_producto, tipo_movimiento, cantidad, motivo, id_usuario)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (id_p, tipo, cant, motivo, id_usuario)
                )
                conn.commit()
                messagebox.showinfo("Éxito", "Movimiento de stock registrado correctamente", parent=modal)
                modal.destroy()
                cargar_datos()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"No se pudo registrar el movimiento:\n{e}", parent=modal)
            finally:
                cursor.close()
                conn.close()

        tk.Button(modal, text="APLICAR MOVIMIENTO", font=("Segoe UI", 11, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                  relief="flat", pady=10, cursor="hand2", command=guardar_ajuste).pack(fill="x", padx=30)

    def abrir_editar_producto():
        sel = tabla.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un producto de la tabla", parent=ventana)
            return
        id_p = int(tabla.item(sel, "values")[0])
        prod = productos_cache[id_p]

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_categoria, nombre FROM categorias ORDER BY nombre")
        cats = cursor.fetchall()
        cursor.execute("SELECT id_proveedor, nombre FROM proveedores ORDER BY nombre")
        provs = cursor.fetchall()
        cursor.close()
        conn.close()

        modal = tk.Toplevel(ventana)
        modal.title("Editar Producto")
        modal.configure(bg=COLOR_TARJETA)
        modal.geometry("460x530")
        modal.grab_set()

        tk.Label(modal, text="✏️ Editar Producto", font=("Segoe UI", 16, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(anchor="w", padx=30, pady=(22, 12))

        def crear_input(etiqueta, valor_inicial=""):
            tk.Label(modal, text=etiqueta, font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", padx=30)
            ent = tk.Entry(modal, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat")
            ent.insert(0, str(valor_inicial))
            ent.pack(fill="x", padx=30, pady=(4, 10), ipady=6)
            return ent

        e_nombre = crear_input("NOMBRE *", prod["nombre"])
        e_desc = crear_input("DESCRIPCIÓN", prod["descripcion"])
        e_compra = crear_input("PRECIO DE COMPRA", "" if prod["precio_compra"] is None else prod["precio_compra"])
        e_venta = crear_input("PRECIO DE VENTA *", prod["precio_venta"])
        e_minimo = crear_input("STOCK MÍNIMO *", prod["stock_minimo"])

        cat_map = {"Sin categoría": None}
        cat_inicial = "Sin categoría"
        for cid, cnom in cats:
            cat_map[cnom] = cid
            if cid == prod["id_categoria"]:
                cat_inicial = cnom

        prov_map = {"Sin proveedor": None}
        prov_inicial = "Sin proveedor"
        for pid, pnom in provs:
            prov_map[pnom] = pid
            if pid == prod["id_proveedor"]:
                prov_inicial = pnom

        fila_sel = tk.Frame(modal, bg=COLOR_TARJETA)
        fila_sel.pack(fill="x", padx=30, pady=(4, 15))

        cat_v = tk.StringVar(value=cat_inicial)
        prov_v = tk.StringVar(value=prov_inicial)

        tk.OptionMenu(fila_sel, cat_v, *cat_map.keys()).pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.OptionMenu(fila_sel, prov_v, *prov_map.keys()).pack(side="left", fill="x", expand=True)

        def guardar_cambios():
            nombre = e_nombre.get().strip()
            desc = e_desc.get().strip()
            if not nombre:
                messagebox.showwarning("Validación", "El nombre es obligatorio", parent=modal)
                return
            try:
                p_venta = float(e_venta.get())
                if p_venta <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Precio de venta inválido", parent=modal)
                return

            p_compra_txt = e_compra.get().strip()
            try:
                p_compra = float(p_compra_txt) if p_compra_txt else None
            except ValueError:
                messagebox.showerror("Error", "Precio de compra inválido", parent=modal)
                return

            try:
                s_min = int(e_minimo.get())
                if s_min < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Stock mínimo inválido", parent=modal)
                return

            conn = conectar()
            cursor = conn.cursor()
            try:
                cursor.execute(
                    """UPDATE productos
                       SET nombre=%s, descripcion=%s, precio_compra=%s, precio_venta=%s,
                           stock_minimo=%s, id_categoria=%s, id_proveedor=%s
                       WHERE id_producto=%s""",
                    (nombre, desc or None, p_compra, p_venta, s_min, cat_map[cat_v.get()], prov_map[prov_v.get()], id_p)
                )
                conn.commit()
                messagebox.showinfo("Éxito", "Producto actualizado correctamente", parent=modal)
                modal.destroy()
                cargar_datos()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"No se pudo actualizar:\n{e}", parent=modal)
            finally:
                cursor.close()
                conn.close()

        tk.Button(modal, text="GUARDAR CAMBIOS", font=("Segoe UI", 11, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                  relief="flat", pady=10, cursor="hand2", command=guardar_cambios).pack(fill="x", padx=30)

    def eliminar_producto():
        if rol.lower() != "admin":
            messagebox.showwarning("Acceso restringido", "Solo un administrador puede eliminar productos", parent=ventana)
            return
        sel = tabla.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un producto de la tabla", parent=ventana)
            return
        id_p = int(tabla.item(sel, "values")[0])
        nombre = tabla.item(sel, "values")[1]

        if not messagebox.askyesno("Confirmar eliminación", f"¿Eliminar permanentemente '{nombre}'?", parent=ventana):
            return

        conn = conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM detalle_ventas WHERE id_producto = %s", (id_p,))
            ventas_asoc = cursor.fetchone()[0]
            if ventas_asoc > 0:
                messagebox.showwarning(
                    "Producto con historial",
                    f"No se puede eliminar '{nombre}' porque tiene {ventas_asoc} venta(s) registrada(s).\nPuedes ajustar su stock a 0 si ya no lo manejas.",
                    parent=ventana
                )
                return

            cursor.execute("DELETE FROM productos WHERE id_producto = %s", (id_p,))
            conn.commit()
            messagebox.showinfo("Éxito", f"Producto '{nombre}' eliminado", parent=ventana)
            cargar_datos()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudo eliminar:\n{e}", parent=ventana)
        finally:
            cursor.close()
            conn.close()

    tk.Button(acciones_frame, text="📦 Ajustar Stock", font=("Segoe UI", 10, "bold"), bg=COLOR_INPUT, fg=COLOR_VERDE,
              relief="flat", cursor="hand2", padx=16, pady=9, command=abrir_ajuste_stock).pack(side="left", padx=(0, 10))

    tk.Button(acciones_frame, text="✏️ Editar Producto", font=("Segoe UI", 10, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
              relief="flat", cursor="hand2", padx=16, pady=9, command=abrir_editar_producto).pack(side="left", padx=(0, 10))

    tk.Button(acciones_frame, text="🗑️ Eliminar Producto", font=("Segoe UI", 10, "bold"), bg=COLOR_INPUT, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=16, pady=9, command=eliminar_producto).pack(side="left")

    cargar_datos()
    return ventana
