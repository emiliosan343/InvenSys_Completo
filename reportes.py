import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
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


def abrir_reportes():
    ventana = tk.Toplevel()
    ventana.title("Reportes y Analítica - InvenSys")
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

    header = tk.Frame(ventana, bg=COLOR_FONDO)
    header.pack(fill="x", padx=40, pady=(25, 10))
    tk.Label(header, text="📊 Reportes y Analítica", font=("Segoe UI", 22, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
    tk.Button(header, text="✕ Cerrar", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=15, pady=6, command=ventana.destroy).pack(side="right")

    # ---------- BARRA DE FECHAS ----------
    barra_fechas = tk.Frame(ventana, bg=COLOR_TARJETA, padx=20, pady=12)
    barra_fechas.pack(fill="x", padx=40, pady=(0, 15))

    hoy_str = datetime.now().strftime("%Y-%m-%d")
    tk.Label(barra_fechas, text="Desde (AAAA-MM-DD):", font=("Segoe UI", 9, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(side="left")
    entry_desde = tk.Entry(barra_fechas, font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat", width=13, justify="center")
    entry_desde.insert(0, hoy_str)
    entry_desde.pack(side="left", padx=(6, 15), ipady=5)

    tk.Label(barra_fechas, text="Hasta (AAAA-MM-DD):", font=("Segoe UI", 9, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(side="left")
    entry_hasta = tk.Entry(barra_fechas, font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat", width=13, justify="center")
    entry_hasta.insert(0, hoy_str)
    entry_hasta.pack(side="left", padx=(6, 15), ipady=5)

    def aplicar_rango(dias):
        fin = datetime.now()
        inicio = fin - timedelta(days=dias)
        entry_desde.delete(0, "end")
        entry_desde.insert(0, inicio.strftime("%Y-%m-%d"))
        entry_hasta.delete(0, "end")
        entry_hasta.insert(0, fin.strftime("%Y-%m-%d"))
        generar_reporte()

    for etiqueta, d in [("Hoy", 0), ("7 días", 7), ("30 días", 30), ("Todo", 3650)]:
        tk.Button(barra_fechas, text=etiqueta, font=("Segoe UI", 9, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                  relief="flat", padx=10, pady=5, cursor="hand2", command=lambda x=d: aplicar_rango(x)).pack(side="left", padx=3)

    tk.Button(barra_fechas, text="🔍 Consultar", font=("Segoe UI", 10, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
              relief="flat", padx=14, pady=5, cursor="hand2", command=lambda: generar_reporte()).pack(side="left", padx=(12, 0))

    # ---------- TARJETAS KPI DEL PERIODO ----------
    kpis_frame = tk.Frame(ventana, bg=COLOR_FONDO)
    kpis_frame.pack(fill="x", padx=34, pady=(0, 12))

    def crear_kpi(titulo, color, icono):
        card = tk.Frame(kpis_frame, bg=COLOR_TARJETA, padx=20, pady=14)
        card.pack(side="left", fill="both", expand=True, padx=6)
        tk.Label(card, text=f"{icono}  {titulo}", font=("Segoe UI", 9, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
        lbl = tk.Label(card, text="$0.00", font=("Segoe UI", 20, "bold"), bg=COLOR_TARJETA, fg=color)
        lbl.pack(anchor="w", pady=(4, 0))
        return lbl

    lbl_ingresos = crear_kpi("Ingresos del periodo", COLOR_VERDE, "💰")
    lbl_ganancia = crear_kpi("Ganancia estimada", COLOR_ACENTO, "📈")
    lbl_tickets = crear_kpi("Ventas realizadas", COLOR_TEXTO, "🧾")
    lbl_unidades = crear_kpi("Unidades vendidas", COLOR_NARANJA, "📦")

    # ---------- CUERPO DIVIDIDO: VENTAS + TOP PRODUCTOS / KARDEX ----------
    cuerpo = tk.Frame(ventana, bg=COLOR_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=40, pady=(0, 25))

    # Izquierda: Historial de ventas
    izq = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=20, pady=18)
    izq.pack(side="left", fill="both", expand=True, padx=(0, 10))

    top_izq = tk.Frame(izq, bg=COLOR_TARJETA)
    top_izq.pack(fill="x", pady=(0, 10))
    tk.Label(top_izq, text="🧾 Historial de Ventas", font=("Segoe UI", 12, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(side="left")

    tabla_ventas = ttk.Treeview(izq, columns=("id", "fecha", "vendedor", "cliente", "total"), show="headings")
    for col, txt, an, anc in [
        ("id", "Ticket", 65, "center"),
        ("fecha", "Fecha / Hora", 145, "center"),
        ("vendedor", "Vendedor", 120, "w"),
        ("cliente", "Cliente", 130, "w"),
        ("total", "Total", 95, "e"),
    ]:
        tabla_ventas.heading(col, text=txt)
        tabla_ventas.column(col, width=an, anchor=anc)
    tabla_ventas.pack(fill="both", expand=True)

    def ver_detalle_ticket(event=None):
        sel = tabla_ventas.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona una venta de la tabla", parent=ventana)
            return
        ticket_txt = tabla_ventas.item(sel, "values")[0]
        id_v = int(ticket_txt.replace("#", ""))

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.nombre, dv.cantidad, dv.precio_unitario, dv.subtotal
            FROM detalle_ventas dv
            JOIN productos p ON dv.id_producto = p.id_producto
            WHERE dv.id_venta = %s
        """, (id_v,))
        detalles = cursor.fetchall()
        cursor.close()
        conn.close()

        modal = tk.Toplevel(ventana)
        modal.title(f"Detalle Ticket #{id_v}")
        modal.configure(bg=COLOR_TARJETA)
        modal.geometry("520x360")
        modal.grab_set()

        tk.Label(modal, text=f"Detalle de Venta #{id_v}", font=("Segoe UI", 14, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(anchor="w", padx=25, pady=(20, 10))
        t_det = ttk.Treeview(modal, columns=("prod", "cant", "pu", "sub"), show="headings")
        for c, t, w, a in [("prod", "Producto", 210, "w"), ("cant", "Cant.", 60, "center"), ("pu", "P. Unit.", 90, "e"), ("sub", "Subtotal", 95, "e")]:
            t_det.heading(c, text=t)
            t_det.column(c, width=w, anchor=a)
        t_det.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        for prod, cant, pu, sub in detalles:
            t_det.insert("", "end", values=(prod, cant, f"${float(pu):.2f}", f"${float(sub):.2f}"))

    tabla_ventas.bind("<Double-1>", ver_detalle_ticket)

    def exportar_ventas_csv():
        filas = [tabla_ventas.item(item, "values") for item in tabla_ventas.get_children()]
        if not filas:
            messagebox.showinfo("Sin datos", "No hay ventas en el periodo para exportar", parent=ventana)
            return
        ruta = filedialog.asksaveasfilename(
            parent=ventana,
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            initialfile=f"reporte_ventas_{entry_desde.get()}_a_{entry_hasta.get()}.csv"
        )
        if not ruta:
            return
        with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Ticket", "Fecha y Hora", "Vendedor", "Cliente", "Total"])
            writer.writerows(filas)
        messagebox.showinfo("Exportado", f"Reporte guardado en:\n{ruta}", parent=ventana)

    pie_izq = tk.Frame(izq, bg=COLOR_TARJETA)
    pie_izq.pack(fill="x", pady=(10, 0))
    tk.Button(pie_izq, text="🔍 Ver detalle del ticket", font=("Segoe UI", 9, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
              relief="flat", padx=12, pady=6, cursor="hand2", command=ver_detalle_ticket).pack(side="left")
    tk.Button(pie_izq, text="📥 Exportar CSV", font=("Segoe UI", 9, "bold"), bg=COLOR_INPUT, fg=COLOR_VERDE,
              relief="flat", padx=12, pady=6, cursor="hand2", command=exportar_ventas_csv).pack(side="right")

    # Derecha: Top productos vendidos & Kardex de movimientos
    der = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=20, pady=18)
    der.pack(side="right", fill="both", expand=True, padx=(10, 0))

    vista_der = tk.StringVar(value="top")
    top_der = tk.Frame(der, bg=COLOR_TARJETA)
    top_der.pack(fill="x", pady=(0, 10))

    lbl_titulo_der = tk.Label(top_der, text="🏆 Productos más vendidos", font=("Segoe UI", 12, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO)
    lbl_titulo_der.pack(side="left")

    tabla_der = ttk.Treeview(der, columns=("col1", "col2", "col3", "col4"), show="headings")
    tabla_der.pack(fill="both", expand=True)

    def configurar_tabla_der(modo):
        vista_der.set(modo)
        if modo == "top":
            lbl_titulo_der.config(text="🏆 Productos más vendidos")
            cols = [("col1", "Producto", 200, "w"), ("col2", "Categoría", 120, "w"), ("col3", "Unidades", 80, "center"), ("col4", "Ingresos", 100, "e")]
        else:
            lbl_titulo_der.config(text="🔄 Movimientos de Inventario (Kardex)")
            cols = [("col1", "Fecha", 130, "center"), ("col2", "Producto", 175, "w"), ("col3", "Tipo / Cant.", 95, "center"), ("col4", "Motivo", 130, "w")]
        for c, t, w, a in cols:
            tabla_der.heading(c, text=t)
            tabla_der.column(c, width=w, anchor=a)
        generar_reporte()

    tk.Button(top_der, text="Kardex", font=("Segoe UI", 9, "bold"), bg=COLOR_INPUT, fg=COLOR_NARANJA,
              relief="flat", padx=10, pady=4, cursor="hand2", command=lambda: configurar_tabla_der("kardex")).pack(side="right", padx=(4, 0))
    tk.Button(top_der, text="Top Productos", font=("Segoe UI", 9, "bold"), bg=COLOR_INPUT, fg=COLOR_VERDE,
              relief="flat", padx=10, pady=4, cursor="hand2", command=lambda: configurar_tabla_der("top")).pack(side="right")

    def generar_reporte():
        desde = entry_desde.get().strip()
        hasta = entry_hasta.get().strip()
        try:
            datetime.strptime(desde, "%Y-%m-%d")
            datetime.strptime(hasta, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Fecha inválida", "Usa el formato AAAA-MM-DD (ej. 2026-12-09)", parent=ventana)
            return

        conn = conectar()
        cursor = conn.cursor()
        try:
            # KPIs
            cursor.execute("""
                SELECT COUNT(*), COALESCE(SUM(total), 0)
                FROM ventas
                WHERE fecha::date BETWEEN %s AND %s
            """, (desde, hasta))
            num_tickets, ingresos = cursor.fetchone()

            cursor.execute("""
                SELECT COALESCE(SUM(dv.cantidad), 0),
                       COALESCE(SUM((dv.precio_unitario - COALESCE(p.precio_compra, dv.precio_unitario)) * dv.cantidad), 0)
                FROM detalle_ventas dv
                JOIN ventas v ON dv.id_venta = v.id_venta
                JOIN productos p ON dv.id_producto = p.id_producto
                WHERE v.fecha::date BETWEEN %s AND %s
            """, (desde, hasta))
            unidades, ganancia = cursor.fetchone()

            lbl_ingresos.config(text=f"${float(ingresos):.2f}")
            lbl_ganancia.config(text=f"${float(ganancia):.2f}")
            lbl_tickets.config(text=str(num_tickets))
            lbl_unidades.config(text=str(unidades))

            # Tabla ventas
            tabla_ventas.delete(*tabla_ventas.get_children())
            cursor.execute("""
                SELECT v.id_venta, TO_CHAR(v.fecha, 'YYYY-MM-DD HH24:MI'),
                       COALESCE(u.nombre, '—'), COALESCE(c.nombre, 'Público general'), v.total
                FROM ventas v
                LEFT JOIN usuarios u ON v.id_usuario = u.id_usuario
                LEFT JOIN clientes c ON v.id_cliente = c.id_cliente
                WHERE v.fecha::date BETWEEN %s AND %s
                ORDER BY v.fecha DESC
            """, (desde, hasta))
            for id_v, f_txt, vend, cli, tot in cursor.fetchall():
                tabla_ventas.insert("", "end", values=(f"#{id_v}", f_txt, vend, cli, f"${float(tot):.2f}"))

            # Tabla derecha
            tabla_der.delete(*tabla_der.get_children())
            if vista_der.get() == "top":
                cursor.execute("""
                    SELECT p.nombre, COALESCE(c.nombre, 'Sin categoría'),
                           SUM(dv.cantidad) AS total_u, SUM(dv.subtotal) AS total_ing
                    FROM detalle_ventas dv
                    JOIN ventas v ON dv.id_venta = v.id_venta
                    JOIN productos p ON dv.id_producto = p.id_producto
                    LEFT JOIN categorias c ON p.id_categoria = c.id_categoria
                    WHERE v.fecha::date BETWEEN %s AND %s
                    GROUP BY p.nombre, c.nombre
                    ORDER BY total_u DESC, total_ing DESC
                    LIMIT 25
                """, (desde, hasta))
                for pnom, cnom, u_sum, ing_sum in cursor.fetchall():
                    tabla_der.insert("", "end", values=(pnom, cnom, u_sum, f"${float(ing_sum):.2f}"))
            else:
                cursor.execute("""
                    SELECT TO_CHAR(m.fecha, 'MM-DD HH24:MI'), p.nombre,
                           m.tipo_movimiento, m.cantidad, COALESCE(m.motivo, '—')
                    FROM movimientos_inventario m
                    JOIN productos p ON m.id_producto = p.id_producto
                    WHERE m.fecha::date BETWEEN %s AND %s
                    ORDER BY m.fecha DESC
                    LIMIT 50
                """, (desde, hasta))
                for f_m, pnom, tipo, cant, mot in cursor.fetchall():
                    signo = "+" if tipo == "entrada" else "-"
                    tabla_der.insert("", "end", values=(f_m, pnom, f"{tipo.upper()} ({signo}{cant})", mot))
        finally:
            cursor.close()
            conn.close()

    configurar_tabla_der("top")
    return ventana
