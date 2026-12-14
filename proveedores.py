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


def abrir_proveedores(rol="admin"):
    ventana = tk.Toplevel()
    ventana.title("Proveedores - InvenSys")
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
    tk.Label(header, text="🚚 Proveedores", font=("Segoe UI", 22, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
    tk.Button(header, text="✕ Cerrar", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=15, pady=6, command=ventana.destroy).pack(side="right")

    cuerpo = tk.Frame(ventana, bg=COLOR_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=40, pady=10)

    # ---------- FORMULARIO (IZQUIERDA) ----------
    form = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=30, pady=28, width=390)
    form.pack(side="left", fill="y", padx=(0, 15))
    form.pack_propagate(False)

    titulo_form = tk.Label(form, text="Nuevo proveedor", font=("Segoe UI", 14, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO)
    titulo_form.pack(anchor="w")

    def campo(etiqueta):
        tk.Label(form, text=etiqueta, font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", pady=(14, 0))
        ent = tk.Entry(form, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat")
        ent.pack(fill="x", pady=(4, 0), ipady=7)
        return ent

    entry_nombre = campo("NOMBRE / RAZÓN SOCIAL *")
    entry_nombre.focus()
    entry_telefono = campo("TELÉFONO")
    entry_correo = campo("CORREO ELECTRÓNICO")

    tk.Label(form, text="DIRECCIÓN", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", pady=(14, 0))
    entry_direccion = tk.Text(form, font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                              insertbackground=COLOR_TEXTO, relief="flat", height=3, wrap="word")
    entry_direccion.pack(fill="x", pady=(4, 0))

    label_estado = tk.Label(form, text="", font=("Segoe UI", 9, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO, wraplength=320, justify="left")
    label_estado.pack(anchor="w", pady=(10, 0))

    editando = {"id": None}

    def limpiar_formulario():
        entry_nombre.delete(0, "end")
        entry_telefono.delete(0, "end")
        entry_correo.delete(0, "end")
        entry_direccion.delete("1.0", "end")
        editando["id"] = None
        titulo_form.config(text="Nuevo proveedor")
        boton_guardar.config(text="GUARDAR PROVEEDOR")
        boton_cancelar.pack_forget()
        label_estado.config(text="")
        entry_nombre.focus()

    def guardar_proveedor():
        nombre = entry_nombre.get().strip()
        telefono = entry_telefono.get().strip()
        correo = entry_correo.get().strip()
        direccion = entry_direccion.get("1.0", "end").strip()

        if not nombre:
            label_estado.config(text="⚠ El nombre del proveedor es obligatorio")
            return

        conn = conectar()
        cursor = conn.cursor()
        try:
            if editando["id"] is None:
                cursor.execute(
                    "INSERT INTO proveedores (nombre, telefono, correo, direccion) VALUES (%s, %s, %s, %s)",
                    (nombre, telefono or None, correo or None, direccion or None)
                )
                msg = f"Proveedor '{nombre}' registrado correctamente"
            else:
                cursor.execute(
                    """UPDATE proveedores
                       SET nombre=%s, telefono=%s, correo=%s, direccion=%s
                       WHERE id_proveedor=%s""",
                    (nombre, telefono or None, correo or None, direccion or None, editando["id"])
                )
                msg = f"Proveedor '{nombre}' actualizado correctamente"

            conn.commit()
            messagebox.showinfo("Éxito", msg, parent=ventana)
            limpiar_formulario()
            cargar_proveedores()
        except Exception as e:
            conn.rollback()
            err_txt = str(e).lower()
            label_estado.config(
                text="⚠ Ya existe un proveedor con ese nombre" if ("duplicate" in err_txt or "unique" in err_txt) else f"⚠ Error: {e}"
            )
        finally:
            cursor.close()
            conn.close()

    boton_guardar = tk.Button(form, text="GUARDAR PROVEEDOR", font=("Segoe UI", 11, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                              relief="flat", pady=11, cursor="hand2", command=guardar_proveedor)
    boton_guardar.pack(fill="x", pady=(16, 0))
    boton_guardar.bind("<Enter>", lambda e: boton_guardar.config(bg=COLOR_ACENTO_HOVER))
    boton_guardar.bind("<Leave>", lambda e: boton_guardar.config(bg=COLOR_ACENTO))

    boton_cancelar = tk.Button(form, text="CANCELAR EDICIÓN", font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                               relief="flat", pady=9, cursor="hand2", command=limpiar_formulario)

    # ---------- TABLA (DERECHA) ----------
    derecha = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=25, pady=25)
    derecha.pack(side="right", fill="both", expand=True)

    top_derecha = tk.Frame(derecha, bg=COLOR_TARJETA)
    top_derecha.pack(fill="x")
    tk.Label(top_derecha, text="Proveedores registrados", font=("Segoe UI", 13, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(side="left")
    contador_label = tk.Label(top_derecha, text="", font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO)
    contador_label.pack(side="right")

    entry_buscar = tk.Entry(derecha, font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                            insertbackground=COLOR_TEXTO, relief="flat")
    entry_buscar.pack(fill="x", pady=(12, 10), ipady=6)
    entry_buscar.insert(0, "Buscar proveedor por nombre o teléfono...")
    entry_buscar.bind("<FocusIn>", lambda e: entry_buscar.delete(0, "end") if entry_buscar.get().startswith("Buscar proveedor") else None)

    tabla_frame = tk.Frame(derecha, bg=COLOR_TARJETA)
    tabla_frame.pack(fill="both", expand=True)

    columnas = ("id", "nombre", "telefono", "correo", "direccion", "productos")
    tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings")
    encabezados = ["ID", "Proveedor", "Teléfono", "Correo", "Dirección", "Productos"]
    anchos = [45, 190, 115, 165, 200, 80]
    for col, txt, an in zip(columnas, encabezados, anchos):
        tabla.heading(col, text=txt)
        tabla.column(col, width=an, anchor="center" if col in ("id", "productos") else "w")

    scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    tabla.pack(fill="both", expand=True)

    datos_proveedores = {}

    def cargar_proveedores():
        tabla.delete(*tabla.get_children())
        filtro = entry_buscar.get().strip().lower()
        if filtro.startswith("buscar proveedor"):
            filtro = ""

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT pr.id_proveedor, pr.nombre, pr.telefono, pr.correo, pr.direccion, COUNT(p.id_producto)
            FROM proveedores pr
            LEFT JOIN productos p ON p.id_proveedor = pr.id_proveedor
            GROUP BY pr.id_proveedor, pr.nombre, pr.telefono, pr.correo, pr.direccion
            ORDER BY pr.nombre
        """)
        filas = cursor.fetchall()
        cursor.close()
        conn.close()

        datos_proveedores.clear()
        mostrados = 0
        for id_pr, nom, tel, cor, direc, num_p in filas:
            datos_proveedores[id_pr] = (nom, tel or "", cor or "", direc or "")
            if filtro and filtro not in nom.lower() and filtro not in (tel or "").lower():
                continue
            tabla.insert("", "end", values=(id_pr, nom, tel or "—", cor or "—", direc or "—", num_p))
            mostrados += 1

        contador_label.config(text=f"{mostrados} proveedor(es)")

    entry_buscar.bind("<KeyRelease>", lambda e: cargar_proveedores())

    def editar_seleccionado():
        sel = tabla.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un proveedor de la tabla", parent=ventana)
            return
        id_pr = int(tabla.item(sel, "values")[0])
        nom, tel, cor, direc = datos_proveedores[id_pr]

        entry_nombre.delete(0, "end")
        entry_nombre.insert(0, nom)
        entry_telefono.delete(0, "end")
        entry_telefono.insert(0, tel)
        entry_correo.delete(0, "end")
        entry_correo.insert(0, cor)
        entry_direccion.delete("1.0", "end")
        entry_direccion.insert("1.0", direc)

        editando["id"] = id_pr
        titulo_form.config(text=f"Editando: {nom}")
        boton_guardar.config(text="ACTUALIZAR PROVEEDOR")
        boton_cancelar.pack(fill="x", pady=(10, 0))
        label_estado.config(text="")

    def eliminar_seleccionado():
        if rol.lower() != "admin":
            messagebox.showwarning("Acceso restringido", "Solo un administrador puede eliminar proveedores", parent=ventana)
            return
        sel = tabla.focus()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un proveedor de la tabla", parent=ventana)
            return
        id_pr = int(tabla.item(sel, "values")[0])
        nom = tabla.item(sel, "values")[1]

        if not messagebox.askyesno("Confirmar eliminación", f"¿Eliminar al proveedor '{nom}'?\nLos productos asociados quedarán sin proveedor.", parent=ventana):
            return

        conn = conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE productos SET id_proveedor = NULL WHERE id_proveedor = %s", (id_pr,))
            cursor.execute("DELETE FROM proveedores WHERE id_proveedor = %s", (id_pr,))
            conn.commit()
            messagebox.showinfo("Éxito", f"Proveedor '{nom}' eliminado", parent=ventana)
            limpiar_formulario()
            cargar_proveedores()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudo eliminar:\n{e}", parent=ventana)
        finally:
            cursor.close()
            conn.close()

    acciones = tk.Frame(derecha, bg=COLOR_TARJETA)
    acciones.pack(fill="x", pady=(15, 0))
    tk.Button(acciones, text="✏️ Editar seleccionado", font=("Segoe UI", 10, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
              relief="flat", cursor="hand2", padx=15, pady=8, command=editar_seleccionado).pack(side="left", padx=(0, 10))
    tk.Button(acciones, text="🗑️ Eliminar seleccionado", font=("Segoe UI", 10, "bold"), bg=COLOR_INPUT, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=15, pady=8, command=eliminar_seleccionado).pack(side="left")

    cargar_proveedores()
    return ventana
