import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from conexion import conectar
from venta import abrir_venta
from inventario import abrir_inventario
from producto import abrir_agregar_producto
from categoria import abrir_categorias
from proveedores import abrir_proveedores
from clientes import abrir_clientes
from reportes import abrir_reportes
from alertas import abrir_alertas_stock

COLOR_FONDO = "#0f0f1a"
COLOR_SIDEBAR = "#161625"
COLOR_TARJETA = "#1a1a2e"
COLOR_INPUT = "#252540"
COLOR_ACENTO = "#6c5ce7"
COLOR_ACENTO_HOVER = "#5a4bd6"
COLOR_TEXTO = "#ffffff"
COLOR_SUBTEXTO = "#9090a8"
COLOR_VERDE = "#00c896"
COLOR_ROJO = "#ff5c5c"
COLOR_NARANJA = "#ffa63d"


def obtener_estadisticas():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM productos")
    total_productos = cursor.fetchone()[0]

    cursor.execute("SELECT COALESCE(SUM(stock), 0) FROM productos")
    total_stock = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM productos WHERE stock <= stock_minimo")
    bajo_stock = cursor.fetchone()[0]

    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas WHERE fecha::date = CURRENT_DATE")
    ventas_hoy = cursor.fetchone()[0]

    cursor.execute("""
        SELECT v.id_venta, TO_CHAR(v.fecha, 'HH24:MI'), COALESCE(c.nombre, 'Público general'), v.total
        FROM ventas v
        LEFT JOIN clientes c ON v.id_cliente = c.id_cliente
        WHERE v.fecha::date = CURRENT_DATE
        ORDER BY v.id_venta DESC
        LIMIT 6
    """)
    ultimas_ventas = cursor.fetchall()

    cursor.execute("""
        SELECT nombre, stock, stock_minimo
        FROM productos
        WHERE stock <= stock_minimo
        ORDER BY stock ASC, nombre ASC
        LIMIT 6
    """)
    productos_criticos = cursor.fetchall()

    cursor.close()
    conn.close()
    return total_productos, total_stock, bajo_stock, ventas_hoy, ultimas_ventas, productos_criticos


def abrir_menu(ventana_login, id_usuario, nombre, rol):
    menu = tk.Toplevel(ventana_login)
    menu.title("Sistema de Inventario - InvenSys")
    menu.attributes("-fullscreen", True)
    menu.configure(bg=COLOR_FONDO)
    menu.bind("<Escape>", lambda e: menu.attributes("-fullscreen", False))

    def cerrar_sesion():
        menu.destroy()
        ventana_login.deiconify()

    def salir_aplicacion():
        if messagebox.askyesno("Salir", "¿Deseas cerrar completamente el sistema?", parent=menu):
            ventana_login.destroy()

    menu.protocol("WM_DELETE_WINDOW", salir_aplicacion)

    # ---------- SIDEBAR ----------
    sidebar = tk.Frame(menu, bg=COLOR_SIDEBAR, width=245)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="📦 InvenSys", font=("Segoe UI", 18, "bold"), bg=COLOR_SIDEBAR, fg=COLOR_TEXTO).pack(pady=(30, 5))
    tk.Label(sidebar, text="Panel de Control", font=("Segoe UI", 9), bg=COLOR_SIDEBAR, fg=COLOR_SUBTEXTO).pack(pady=(0, 25))

    def abrir_modulo_y_refrescar(funcion_abrir, *args):
        subventana = funcion_abrir(*args)
        if subventana is not None:
            menu.wait_window(subventana)
        refrescar_estadisticas()

    opciones_sidebar = [
        ("🏠  Dashboard", True, lambda: refrescar_estadisticas()),
        ("🛒  Registrar Venta", False, lambda: abrir_modulo_y_refrescar(abrir_venta, id_usuario)),
        ("📋  Inventario", False, lambda: abrir_modulo_y_refrescar(abrir_inventario, id_usuario, rol)),
        ("➕  Agregar Producto", False, lambda: abrir_modulo_y_refrescar(abrir_agregar_producto)),
        ("🏷️  Categorías", False, lambda: abrir_modulo_y_refrescar(abrir_categorias, rol)),
        ("🚚  Proveedores", False, lambda: abrir_modulo_y_refrescar(abrir_proveedores, rol)),
        ("👥  Clientes", False, lambda: abrir_modulo_y_refrescar(abrir_clientes, rol)),
        ("📊  Reportes", False, lambda: abrir_modulo_y_refrescar(abrir_reportes)),
        ("⚠️  Alertas de Stock", False, lambda: abrir_modulo_y_refrescar(abrir_alertas_stock, id_usuario)),
    ]

    for texto, activo, comando in opciones_sidebar:
        bg = COLOR_ACENTO if activo else COLOR_SIDEBAR
        btn = tk.Button(sidebar, text=texto, font=("Segoe UI", 11), bg=bg, fg=COLOR_TEXTO,
                        relief="flat", anchor="w", padx=25, pady=11, width=22, cursor="hand2",
                        activebackground=COLOR_ACENTO_HOVER, activeforeground=COLOR_TEXTO,
                        command=comando)
        btn.pack(fill="x")
        if not activo:
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#242438"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLOR_SIDEBAR))

    tk.Frame(sidebar, bg=COLOR_SIDEBAR).pack(expand=True, fill="both")

    btn_salir = tk.Button(sidebar, text="🚪  Cerrar Sesión", font=("Segoe UI", 11), bg=COLOR_SIDEBAR, fg=COLOR_ROJO,
                          relief="flat", anchor="w", padx=25, pady=14, width=22, cursor="hand2",
                          command=cerrar_sesion)
    btn_salir.pack(fill="x", pady=(0, 20))
    btn_salir.bind("<Enter>", lambda e: btn_salir.config(bg="#242438"))
    btn_salir.bind("<Leave>", lambda e: btn_salir.config(bg=COLOR_SIDEBAR))

    # ---------- CONTENIDO PRINCIPAL ----------
    contenido = tk.Frame(menu, bg=COLOR_FONDO)
    contenido.pack(side="left", fill="both", expand=True)

    # Header
    header = tk.Frame(contenido, bg=COLOR_FONDO)
    header.pack(fill="x", padx=40, pady=(28, 10))

    izq = tk.Frame(header, bg=COLOR_FONDO)
    izq.pack(side="left")
    tk.Label(izq, text=f"Bienvenido, {nombre} 👋", font=("Segoe UI", 22, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(anchor="w")
    fecha_hoy = datetime.now().strftime("%d/%m/%Y")
    tk.Label(izq, text=f"Sesión activa • Fecha: {fecha_hoy}", font=("Segoe UI", 10), bg=COLOR_FONDO, fg=COLOR_SUBTEXTO).pack(anchor="w")

    der = tk.Frame(header, bg=COLOR_FONDO)
    der.pack(side="right")
    tk.Label(der, text=f"ROL: {rol.upper()}", font=("Segoe UI", 10, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO, padx=15, pady=6).pack(side="left", padx=(0, 10))
    tk.Button(der, text="✕ Salir", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=14, pady=6, command=salir_aplicacion).pack(side="left")

    tk.Frame(contenido, bg="#22223a", height=1).pack(fill="x", padx=40, pady=10)

    # Tarjetas de estadísticas
    total_productos, total_stock, bajo_stock, ventas_hoy, ultimas_ventas, productos_criticos = obtener_estadisticas()

    tarjetas_frame = tk.Frame(contenido, bg=COLOR_FONDO)
    tarjetas_frame.pack(fill="x", padx=40, pady=15)

    def crear_tarjeta(padre, titulo, valor, color, icono):
        card = tk.Frame(padre, bg=COLOR_TARJETA, padx=25, pady=18)
        card.pack(side="left", fill="both", expand=True, padx=8)
        label_icono = tk.Label(card, text=icono, font=("Segoe UI", 22), bg=COLOR_TARJETA, fg=color)
        label_icono.pack(anchor="w")
        label_valor = tk.Label(card, text=str(valor), font=("Segoe UI", 24, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO)
        label_valor.pack(anchor="w", pady=(6, 0))
        tk.Label(card, text=titulo, font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
        return label_valor, label_icono

    label_productos, _ = crear_tarjeta(tarjetas_frame, "Productos registrados", total_productos, COLOR_ACENTO, "📦")
    label_stock, _ = crear_tarjeta(tarjetas_frame, "Unidades en stock", total_stock, COLOR_VERDE, "📈")
    label_bajo_stock, icono_bajo = crear_tarjeta(
        tarjetas_frame,
        "Productos con bajo stock",
        bajo_stock,
        COLOR_ROJO if bajo_stock > 0 else COLOR_VERDE,
        "⚠️"
    )
    label_ventas, _ = crear_tarjeta(tarjetas_frame, "Ventas de hoy ($)", f"{ventas_hoy:.2f}", COLOR_NARANJA, "💰")

    # Accesos rápidos
    tk.Label(contenido, text="Accesos rápidos", font=("Segoe UI", 14, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(anchor="w", padx=48, pady=(15, 10))

    accesos_frame = tk.Frame(contenido, bg=COLOR_FONDO)
    accesos_frame.pack(fill="x", padx=40)

    def crear_acceso(padre, texto, icono, comando):
        btn = tk.Button(padre, text=f"{icono}\n{texto}", font=("Segoe UI", 11, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO,
                        relief="flat", height=3, cursor="hand2",
                        activebackground=COLOR_ACENTO, activeforeground=COLOR_TEXTO,
                        command=comando)
        btn.pack(side="left", fill="x", expand=True, padx=8)
        btn.bind("<Enter>", lambda e: btn.config(bg=COLOR_ACENTO))
        btn.bind("<Leave>", lambda e: btn.config(bg=COLOR_TARJETA))
        return btn

    crear_acceso(accesos_frame, "Nueva Venta", "🛒", lambda: abrir_modulo_y_refrescar(abrir_venta, id_usuario))
    crear_acceso(accesos_frame, "Ver Inventario", "📋", lambda: abrir_modulo_y_refrescar(abrir_inventario, id_usuario, rol))
    crear_acceso(accesos_frame, "Agregar Producto", "➕", lambda: abrir_modulo_y_refrescar(abrir_agregar_producto))
    crear_acceso(accesos_frame, "Ver Reportes", "📊", lambda: abrir_modulo_y_refrescar(abrir_reportes))
    crear_acceso(accesos_frame, "Alertas Stock", "⚠️", lambda: abrir_modulo_y_refrescar(abrir_alertas_stock, id_usuario))

    # ---------- RESUMEN INFERIOR EN VIVO ----------
    resumen_frame = tk.Frame(contenido, bg=COLOR_FONDO)
    resumen_frame.pack(fill="both", expand=True, padx=40, pady=(20, 25))

    estilo = ttk.Style()
    estilo.theme_use("clam")
    estilo.configure("Dash.Treeview", background=COLOR_TARJETA, fieldbackground=COLOR_TARJETA,
                     foreground=COLOR_TEXTO, rowheight=30, font=("Segoe UI", 10), borderwidth=0)
    estilo.configure("Dash.Treeview.Heading", background=COLOR_INPUT, foreground=COLOR_TEXTO,
                     font=("Segoe UI", 9, "bold"), borderwidth=0)

    # Panel izquierdo: Últimas ventas de hoy
    panel_ventas = tk.Frame(resumen_frame, bg=COLOR_TARJETA, padx=20, pady=18)
    panel_ventas.pack(side="left", fill="both", expand=True, padx=8)
    tk.Label(panel_ventas, text="🧾 Últimas ventas de hoy", font=("Segoe UI", 12, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(anchor="w", pady=(0, 10))

    tabla_ventas = ttk.Treeview(panel_ventas, columns=("ticket", "hora", "cliente", "total"), show="headings", style="Dash.Treeview", height=6)
    tabla_ventas.heading("ticket", text="Ticket")
    tabla_ventas.heading("hora", text="Hora")
    tabla_ventas.heading("cliente", text="Cliente")
    tabla_ventas.heading("total", text="Total")
    tabla_ventas.column("ticket", width=70, anchor="center")
    tabla_ventas.column("hora", width=80, anchor="center")
    tabla_ventas.column("cliente", width=180, anchor="w")
    tabla_ventas.column("total", width=100, anchor="e")
    tabla_ventas.pack(fill="both", expand=True)

    # Panel derecho: Productos críticos
    panel_criticos = tk.Frame(resumen_frame, bg=COLOR_TARJETA, padx=20, pady=18)
    panel_criticos.pack(side="right", fill="both", expand=True, padx=8)
    tk.Label(panel_criticos, text="⚠️ Productos con stock bajo o agotado", font=("Segoe UI", 12, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(anchor="w", pady=(0, 10))

    tabla_criticos = ttk.Treeview(panel_criticos, columns=("producto", "stock", "minimo"), show="headings", style="Dash.Treeview", height=6)
    tabla_criticos.heading("producto", text="Producto")
    tabla_criticos.heading("stock", text="Stock")
    tabla_criticos.heading("minimo", text="Mínimo")
    tabla_criticos.column("producto", width=230, anchor="w")
    tabla_criticos.column("stock", width=80, anchor="center")
    tabla_criticos.column("minimo", width=80, anchor="center")
    tabla_criticos.tag_configure("critico", foreground=COLOR_ROJO)
    tabla_criticos.pack(fill="both", expand=True)

    def poblar_tablas_resumen(uv, pc):
        tabla_ventas.delete(*tabla_ventas.get_children())
        for id_v, hora, cli, tot in uv:
            tabla_ventas.insert("", "end", values=(f"#{id_v}", hora, cli, f"${tot:.2f}"))

        tabla_criticos.delete(*tabla_criticos.get_children())
        for prod, stk, smin in pc:
            tabla_criticos.insert("", "end", values=(prod, stk, smin), tags=("critico",))

    poblar_tablas_resumen(ultimas_ventas, productos_criticos)

    def refrescar_estadisticas():
        try:
            tp, ts, bs, vh, uv, pc = obtener_estadisticas()
            label_productos.config(text=str(tp))
            label_stock.config(text=str(ts))
            color_bs = COLOR_ROJO if bs > 0 else COLOR_VERDE
            label_bajo_stock.config(text=str(bs), fg=color_bs)
            icono_bajo.config(fg=color_bs)
            label_ventas.config(text=f"{vh:.2f}")
            poblar_tablas_resumen(uv, pc)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron actualizar las estadísticas:\n{e}", parent=menu)
