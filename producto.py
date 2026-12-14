import tkinter as tk
from tkinter import messagebox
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


def abrir_agregar_producto():
    ventana = tk.Toplevel()
    ventana.title("Agregar Producto - InvenSys")
    ventana.attributes("-fullscreen", True)
    ventana.configure(bg=COLOR_FONDO)
    ventana.bind("<Escape>", lambda e: ventana.destroy())

    header = tk.Frame(ventana, bg=COLOR_FONDO)
    header.pack(fill="x", padx=40, pady=(25, 10))
    tk.Label(header, text="➕ Agregar Producto", font=("Segoe UI", 22, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
    tk.Button(header, text="✕ Cerrar", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=15, pady=6, command=ventana.destroy).pack(side="right")

    cuerpo = tk.Frame(ventana, bg=COLOR_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=40, pady=10)

    # ---------- FORMULARIO (IZQUIERDA) ----------
    form = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=35, pady=30)
    form.pack(side="left", fill="both", expand=True, padx=(0, 15))

    def campo_texto(padre, etiqueta, ancho=42):
        tk.Label(padre, text=etiqueta, font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", pady=(12, 0))
        entry = tk.Entry(padre, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                         insertbackground=COLOR_TEXTO, relief="flat", width=ancho)
        entry.pack(anchor="w", pady=(5, 0), ipady=8)
        return entry

    tk.Label(form, text="Datos del producto", font=("Segoe UI", 14, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(anchor="w")

    entry_nombre = campo_texto(form, "NOMBRE DEL PRODUCTO *")
    entry_nombre.focus()
    entry_descripcion = campo_texto(form, "DESCRIPCIÓN")

    fila_precios = tk.Frame(form, bg=COLOR_TARJETA)
    fila_precios.pack(fill="x", pady=(12, 0))

    sub1 = tk.Frame(fila_precios, bg=COLOR_TARJETA)
    sub1.pack(side="left", padx=(0, 15))
    tk.Label(sub1, text="PRECIO DE COMPRA", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
    entry_precio_compra = tk.Entry(sub1, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                                   insertbackground=COLOR_TEXTO, relief="flat", width=18)
    entry_precio_compra.pack(pady=(5, 0), ipady=8)

    sub2 = tk.Frame(fila_precios, bg=COLOR_TARJETA)
    sub2.pack(side="left")
    tk.Label(sub2, text="PRECIO DE VENTA *", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
    entry_precio_venta = tk.Entry(sub2, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                                  insertbackground=COLOR_TEXTO, relief="flat", width=18)
    entry_precio_venta.pack(pady=(5, 0), ipady=8)

    fila_stock = tk.Frame(form, bg=COLOR_TARJETA)
    fila_stock.pack(fill="x", pady=(12, 0))

    sub3 = tk.Frame(fila_stock, bg=COLOR_TARJETA)
    sub3.pack(side="left", padx=(0, 15))
    tk.Label(sub3, text="STOCK INICIAL", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
    entry_stock = tk.Entry(sub3, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                           insertbackground=COLOR_TEXTO, relief="flat", width=18)
    entry_stock.insert(0, "0")
    entry_stock.pack(pady=(5, 0), ipady=8)

    sub4 = tk.Frame(fila_stock, bg=COLOR_TARJETA)
    sub4.pack(side="left")
    tk.Label(sub4, text="STOCK MÍNIMO (alerta)", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
    entry_stock_minimo = tk.Entry(sub4, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                                  insertbackground=COLOR_TEXTO, relief="flat", width=18)
    entry_stock_minimo.insert(0, "5")
    entry_stock_minimo.pack(pady=(5, 0), ipady=8)

    def cargar_categorias():
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_categoria, nombre FROM categorias ORDER BY nombre")
        datos = cursor.fetchall()
        cursor.close()
        conn.close()
        return datos

    def cargar_proveedores():
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_proveedor, nombre FROM proveedores ORDER BY nombre")
        datos = cursor.fetchall()
        cursor.close()
        conn.close()
        return datos

    categorias = cargar_categorias()
    proveedores = cargar_proveedores()

    fila_selects = tk.Frame(form, bg=COLOR_TARJETA)
    fila_selects.pack(fill="x", pady=(12, 0))

    sub5 = tk.Frame(fila_selects, bg=COLOR_TARJETA)
    sub5.pack(side="left", padx=(0, 15))
    tk.Label(sub5, text="CATEGORÍA", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
    categoria_var = tk.StringVar(value="Sin categoría")
    opciones_cat = ["Sin categoría"] + [c[1] for c in categorias]
    menu_cat = tk.OptionMenu(sub5, categoria_var, *opciones_cat)
    menu_cat.config(font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO, relief="flat", width=18)
    menu_cat.pack(pady=(5, 0), ipady=4)

    sub6 = tk.Frame(fila_selects, bg=COLOR_TARJETA)
    sub6.pack(side="left")
    tk.Label(sub6, text="PROVEEDOR", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
    proveedor_var = tk.StringVar(value="Sin proveedor")
    opciones_prov = ["Sin proveedor"] + [p[1] for p in proveedores]
    menu_prov = tk.OptionMenu(sub6, proveedor_var, *opciones_prov)
    menu_prov.config(font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO, relief="flat", width=18)
    menu_prov.pack(pady=(5, 0), ipady=4)

    label_estado = tk.Label(form, text="", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO)
    label_estado.pack(anchor="w", pady=(15, 0))

    def limpiar_formulario():
        entry_nombre.delete(0, "end")
        entry_descripcion.delete(0, "end")
        entry_precio_compra.delete(0, "end")
        entry_precio_venta.delete(0, "end")
        entry_stock.delete(0, "end")
        entry_stock.insert(0, "0")
        entry_stock_minimo.delete(0, "end")
        entry_stock_minimo.insert(0, "5")
        categoria_var.set("Sin categoría")
        proveedor_var.set("Sin proveedor")
        label_estado.config(text="")
        entry_nombre.focus()

    def guardar_producto():
        nombre = entry_nombre.get().strip()
        descripcion = entry_descripcion.get().strip()

        if not nombre:
            label_estado.config(text="⚠ El nombre del producto es obligatorio", fg=COLOR_ROJO)
            return

        try:
            precio_venta = float(entry_precio_venta.get())
            if precio_venta <= 0:
                raise ValueError
        except ValueError:
            label_estado.config(text="⚠ El precio de venta debe ser un número mayor a 0", fg=COLOR_ROJO)
            return

        precio_compra = entry_precio_compra.get().strip()
        try:
            precio_compra = float(precio_compra) if precio_compra else None
            if precio_compra is not None and precio_compra < 0:
                raise ValueError
        except ValueError:
            label_estado.config(text="⚠ El precio de compra debe ser un número válido", fg=COLOR_ROJO)
            return

        if precio_compra is not None and precio_venta < precio_compra:
            if not messagebox.askyesno(
                "Margen negativo",
                f"El precio de venta (${precio_venta:.2f}) es menor al precio de compra (${precio_compra:.2f}).\n¿Deseas guardarlo de todas formas?",
                parent=ventana
            ):
                return

        try:
            stock = int(entry_stock.get())
            stock_minimo = int(entry_stock_minimo.get())
            if stock < 0 or stock_minimo < 0:
                raise ValueError
        except ValueError:
            label_estado.config(text="⚠ Stock y stock mínimo deben ser números enteros válidos", fg=COLOR_ROJO)
            return

        id_categoria = None
        if categoria_var.get() != "Sin categoría":
            id_categoria = next(c[0] for c in categorias if c[1] == categoria_var.get())

        id_proveedor = None
        if proveedor_var.get() != "Sin proveedor":
            id_proveedor = next(p[0] for p in proveedores if p[1] == proveedor_var.get())

        conn = conectar()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO productos (nombre, descripcion, precio_venta, precio_compra, stock, stock_minimo, id_categoria, id_proveedor)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_producto""",
                (nombre, descripcion or None, precio_venta, precio_compra, stock, stock_minimo, id_categoria, id_proveedor)
            )
            nuevo_id = cursor.fetchone()[0]
            if stock > 0:
                cursor.execute(
                    """INSERT INTO movimientos_inventario (id_producto, tipo_movimiento, cantidad, motivo)
                       VALUES (%s, 'entrada', %s, 'Stock inicial')""",
                    (nuevo_id, stock)
                )
            conn.commit()
            messagebox.showinfo("Éxito", f"Producto '{nombre}' agregado correctamente", parent=ventana)
            limpiar_formulario()
            actualizar_vista_previa()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudo guardar el producto\n{e}", parent=ventana)
        finally:
            cursor.close()
            conn.close()

    botones_form = tk.Frame(form, bg=COLOR_TARJETA)
    botones_form.pack(fill="x", pady=(20, 0))

    boton_guardar = tk.Button(botones_form, text="GUARDAR PRODUCTO", font=("Segoe UI", 12, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                              relief="flat", pady=12, cursor="hand2", command=guardar_producto)
    boton_guardar.pack(side="left", fill="x", expand=True, padx=(0, 10))
    boton_guardar.bind("<Enter>", lambda e: boton_guardar.config(bg=COLOR_ACENTO_HOVER))
    boton_guardar.bind("<Leave>", lambda e: boton_guardar.config(bg=COLOR_ACENTO))

    boton_limpiar = tk.Button(botones_form, text="LIMPIAR", font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                              relief="flat", pady=12, cursor="hand2", width=12, command=limpiar_formulario)
    boton_limpiar.pack(side="left")

    # ---------- ÚLTIMOS PRODUCTOS AGREGADOS (DERECHA) ----------
    derecha = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=25, pady=25, width=360)
    derecha.pack(side="right", fill="y")
    derecha.pack_propagate(False)

    tk.Label(derecha, text="Últimos productos agregados", font=("Segoe UI", 13, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(anchor="w")

    lista_frame = tk.Frame(derecha, bg=COLOR_TARJETA)
    lista_frame.pack(fill="both", expand=True, pady=(15, 0))

    def actualizar_vista_previa():
        for widget in lista_frame.winfo_children():
            widget.destroy()

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT nombre, precio_venta, stock FROM productos ORDER BY id_producto DESC LIMIT 8")
        recientes = cursor.fetchall()
        cursor.close()
        conn.close()

        if not recientes:
            tk.Label(lista_frame, text="Aún no hay productos", font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(pady=20)
            return

        for nombre, precio, stock in recientes:
            item = tk.Frame(lista_frame, bg=COLOR_INPUT, padx=15, pady=10)
            item.pack(fill="x", pady=5)
            tk.Label(item, text=nombre, font=("Segoe UI", 10, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO, anchor="w").pack(fill="x")
            info = tk.Frame(item, bg=COLOR_INPUT)
            info.pack(fill="x", pady=(4, 0))
            tk.Label(info, text=f"${float(precio):.2f}", font=("Segoe UI", 9), bg=COLOR_INPUT, fg=COLOR_VERDE).pack(side="left")
            tk.Label(info, text=f"Stock: {stock}", font=("Segoe UI", 9), bg=COLOR_INPUT, fg=COLOR_SUBTEXTO).pack(side="right")

    actualizar_vista_previa()
    return ventana
