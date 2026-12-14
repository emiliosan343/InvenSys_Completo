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


def abrir_alertas_stock(id_usuario=None):
    ventana = tk.Toplevel()
    ventana.title("Alertas de Stock - InvenSys")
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
    tk.Label(header, text="⚠️ Centro de Alertas de Stock", font=("Segoe UI", 22, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
    tk.Button(header, text="✕ Cerrar", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=15, pady=6, command=ventana.destroy).pack(side="right")

    resumen_bar = tk.Frame(ventana, bg=COLOR_TARJETA, padx=25, pady=14)
    resumen_bar.pack(fill="x", padx=40, pady=(0, 15))
    lbl_resumen = tk.Label(resumen_bar, text="", font=("Segoe UI", 11, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO)
    lbl_resumen.pack(side="left")

    tabla_frame = tk.Frame(ventana, bg=COLOR_TARJETA)
    tabla_frame.pack(fill="both", expand=True, padx=40, pady=(0, 15))

    columnas = ("id", "producto", "categoria", "proveedor", "stock", "minimo", "deficit", "nivel")
    tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings")
    encabezados = ["ID", "Producto", "Categoría", "Proveedor", "Stock Actual", "Stock Mínimo", "Déficit", "Prioridad"]
    anchos = [50, 230, 140, 150, 100, 100, 90, 130]
    for col, txt, an in zip(columnas, encabezados, anchos):
        tabla.heading(col, text=txt)
        tabla.column(col, width=an, anchor="center" if col not in ("producto", "categoria", "proveedor") else "w")

    scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    tabla.pack(fill="both", expand=True)

    tabla.tag_configure("agotado", foreground=COLOR_ROJO)
    tabla.tag_configure("bajo", foreground=COLOR_NARANJA)

    # Barra de reabastecimiento rápido
    reab_frame = tk.Frame(ventana, bg=COLOR_TARJETA, padx=25, pady=16)
    reab_frame.pack(fill="x", padx=40, pady=(0, 25))

    lbl_sel = tk.Label(reab_frame, text="Selecciona un producto con alerta para reabastecer:", font=("Segoe UI", 10, "bold"),
                       bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO)
    lbl_sel.pack(side="left")

    def cargar_alertas():
        tabla.delete(*tabla.get_children())
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.id_producto, p.nombre, COALESCE(c.nombre, 'Sin categoría'),
                   COALESCE(pr.nombre, 'Sin proveedor'), p.stock, p.stock_minimo
            FROM productos p
            LEFT JOIN categorias c ON p.id_categoria = c.id_categoria
            LEFT JOIN proveedores pr ON p.id_proveedor = pr.id_proveedor
            WHERE p.stock <= p.stock_minimo
            ORDER BY p.stock ASC, p.nombre ASC
        """)
        filas = cursor.fetchall()
        cursor.close()
        conn.close()

        agotados = 0
        for id_p, nom, cat, prov, stk, smin in filas:
            deficit = max(1, (smin - stk) + 5)
            if stk == 0:
                agotados += 1
                nivel = "🔴 AGOTADO"
                tag = "agotado"
            else:
                nivel = "🟠 STOCK BAJO"
                tag = "bajo"
            tabla.insert("", "end", values=(id_p, nom, cat, prov, stk, smin, f"+{deficit} sug.", nivel), tags=(tag,))

        if not filas:
            lbl_resumen.config(text="✔ ¡Todo el inventario se encuentra por encima del stock mínimo!", fg=COLOR_VERDE)
        else:
            lbl_resumen.config(
                text=f"Total en alerta: {len(filas)} producto(s)   |   Agotados (0 unidades): {agotados}",
                fg=COLOR_ROJO if agotados > 0 else COLOR_NARANJA
            )

    def al_seleccionar(event=None):
        sel = tabla.focus()
        if not sel:
            return
        vals = tabla.item(sel, "values")
        lbl_sel.config(text=f"Reabastecer: {vals[1]} (Actual: {vals[4]} / Mínimo: {vals[5]})", fg=COLOR_VERDE)

    tabla.bind("<<TreeviewSelect>>", al_seleccionar)

    def reabastecer():
        sel = tabla.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un producto de la lista", parent=ventana)
            return
        id_p = int(tabla.item(sel, "values")[0])
        nombre = tabla.item(sel, "values")[1]
        try:
            cant = int(entry_cant.get())
            if cant <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingresa una cantidad entera mayor a 0", parent=ventana)
            return

        conn = conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE productos SET stock = stock + %s WHERE id_producto = %s", (cant, id_p))
            cursor.execute(
                """INSERT INTO movimientos_inventario (id_producto, tipo_movimiento, cantidad, motivo, id_usuario)
                   VALUES (%s, 'entrada', %s, 'Reabastecimiento desde alertas', %s)""",
                (id_p, cant, id_usuario)
            )
            conn.commit()
            messagebox.showinfo("Stock actualizado", f"Se agregaron +{cant} unidades a '{nombre}'", parent=ventana)
            entry_cant.delete(0, "end")
            entry_cant.insert(0, "10")
            lbl_sel.config(text="Selecciona un producto con alerta para reabastecer:", fg=COLOR_SUBTEXTO)
            cargar_alertas()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudo reabastecer:\n{e}", parent=ventana)
        finally:
            cursor.close()
            conn.close()

    btn_reab = tk.Button(reab_frame, text="⚡ REGISTRAR ENTRADA", font=("Segoe UI", 10, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                         relief="flat", padx=18, pady=8, cursor="hand2", command=reabastecer)
    btn_reab.pack(side="right")

    entry_cant = tk.Entry(reab_frame, font=("Segoe UI", 11, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                          insertbackground=COLOR_TEXTO, relief="flat", width=8, justify="center")
    entry_cant.insert(0, "10")
    entry_cant.pack(side="right", padx=10, ipady=6)

    tk.Label(reab_frame, text="Unidades a ingresar:", font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(side="right")

    cargar_alertas()
    return ventana
