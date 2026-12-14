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


def abrir_categorias(rol="admin"):
    ventana = tk.Toplevel()
    ventana.title("Categorías - InvenSys")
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
    tk.Label(header, text="🏷️ Categorías", font=("Segoe UI", 22, "bold"), bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
    tk.Button(header, text="✕ Cerrar", font=("Segoe UI", 10, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO,
              relief="flat", cursor="hand2", padx=15, pady=6, command=ventana.destroy).pack(side="right")

    cuerpo = tk.Frame(ventana, bg=COLOR_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=40, pady=10)

    # ---------- FORMULARIO (IZQUIERDA) ----------
    form = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=30, pady=30, width=380)
    form.pack(side="left", fill="y", padx=(0, 15))
    form.pack_propagate(False)

    titulo_form = tk.Label(form, text="Nueva categoría", font=("Segoe UI", 14, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO)
    titulo_form.pack(anchor="w")

    tk.Label(form, text="NOMBRE *", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", pady=(20, 0))
    entry_nombre = tk.Entry(form, font=("Segoe UI", 11), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                            insertbackground=COLOR_TEXTO, relief="flat")
    entry_nombre.pack(fill="x", pady=(5, 0), ipady=8)
    entry_nombre.focus()

    tk.Label(form, text="DESCRIPCIÓN", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w", pady=(15, 0))
    entry_descripcion = tk.Text(form, font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                                insertbackground=COLOR_TEXTO, relief="flat", height=5, wrap="word")
    entry_descripcion.pack(fill="x", pady=(5, 0))

    label_estado = tk.Label(form, text="", font=("Segoe UI", 9, "bold"), bg=COLOR_TARJETA, fg=COLOR_ROJO, wraplength=320, justify="left")
    label_estado.pack(anchor="w", pady=(12, 0))

    editando = {"id": None}

    def limpiar_formulario():
        entry_nombre.delete(0, "end")
        entry_descripcion.delete("1.0", "end")
        editando["id"] = None
        titulo_form.config(text="Nueva categoría")
        boton_guardar.config(text="GUARDAR CATEGORÍA")
        boton_cancelar.pack_forget()
        label_estado.config(text="")
        entry_nombre.focus()

    def guardar_categoria():
        nombre = entry_nombre.get().strip()
        descripcion = entry_descripcion.get("1.0", "end").strip()

        if not nombre:
            label_estado.config(text="⚠ El nombre es obligatorio")
            return

        conn = conectar()
        cursor = conn.cursor()
        try:
            if editando["id"] is None:
                cursor.execute(
                    "INSERT INTO categorias (nombre, descripcion) VALUES (%s, %s)",
                    (nombre, descripcion or None)
                )
                mensaje = f"Categoría '{nombre}' creada correctamente"
            else:
                cursor.execute(
                    "UPDATE categorias SET nombre = %s, descripcion = %s WHERE id_categoria = %s",
                    (nombre, descripcion or None, editando["id"])
                )
                mensaje = f"Categoría '{nombre}' actualizada correctamente"

            conn.commit()
            messagebox.showinfo("Éxito", mensaje, parent=ventana)
            limpiar_formulario()
            cargar_categorias()
        except Exception as e:
            conn.rollback()
            err_txt = str(e).lower()
            label_estado.config(
                text="⚠ Ya existe una categoría con ese nombre" if ("duplicate" in err_txt or "unique" in err_txt) else f"⚠ Error: {e}"
            )
        finally:
            cursor.close()
            conn.close()

    def cancelar_edicion():
        limpiar_formulario()

    boton_guardar = tk.Button(form, text="GUARDAR CATEGORÍA", font=("Segoe UI", 11, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                              relief="flat", pady=12, cursor="hand2", command=guardar_categoria)
    boton_guardar.pack(fill="x", pady=(20, 0))
    boton_guardar.bind("<Enter>", lambda e: boton_guardar.config(bg=COLOR_ACENTO_HOVER))
    boton_guardar.bind("<Leave>", lambda e: boton_guardar.config(bg=COLOR_ACENTO))

    boton_cancelar = tk.Button(form, text="CANCELAR EDICIÓN", font=("Segoe UI", 10), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                               relief="flat", pady=10, cursor="hand2", command=cancelar_edicion)

    # ---------- TABLA (DERECHA) ----------
    derecha = tk.Frame(cuerpo, bg=COLOR_TARJETA, padx=25, pady=25)
    derecha.pack(side="right", fill="both", expand=True)

    top_derecha = tk.Frame(derecha, bg=COLOR_TARJETA)
    top_derecha.pack(fill="x")
    tk.Label(top_derecha, text="Categorías registradas", font=("Segoe UI", 13, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(side="left")
    contador_label = tk.Label(top_derecha, text="", font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO)
    contador_label.pack(side="right")

    tabla_frame = tk.Frame(derecha, bg=COLOR_TARJETA)
    tabla_frame.pack(fill="both", expand=True, pady=(15, 0))

    columnas = ("id", "nombre", "descripcion", "productos")
    tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings")
    tabla.heading("id", text="ID")
    tabla.heading("nombre", text="Nombre")
    tabla.heading("descripcion", text="Descripción")
    tabla.heading("productos", text="Productos")
    tabla.column("id", width=50, anchor="center")
    tabla.column("nombre", width=180)
    tabla.column("descripcion", width=350)
    tabla.column("productos", width=90, anchor="center")

    scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    tabla.pack(fill="both", expand=True)

    datos_categorias = {}

    def cargar_categorias():
        tabla.delete(*tabla.get_children())
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.id_categoria, c.nombre, c.descripcion, COUNT(p.id_producto)
            FROM categorias c
            LEFT JOIN productos p ON p.id_categoria = c.id_categoria
            GROUP BY c.id_categoria, c.nombre, c.descripcion
            ORDER BY c.nombre
        """)
        filas = cursor.fetchall()
        cursor.close()
        conn.close()

        datos_categorias.clear()
        for id_cat, nombre, desc, num_productos in filas:
            datos_categorias[id_cat] = (nombre, desc or "")
            tabla.insert("", "end", values=(id_cat, nombre, desc or "—", num_productos))

        contador_label.config(text=f"{len(filas)} categoría(s)")

    def editar_seleccionada():
        seleccion = tabla.focus()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona una categoría de la tabla", parent=ventana)
            return
        id_cat = int(tabla.item(seleccion, "values")[0])
        nombre, desc = datos_categorias[id_cat]

        entry_nombre.delete(0, "end")
        entry_nombre.insert(0, nombre)
        entry_descripcion.delete("1.0", "end")
        entry_descripcion.insert("1.0", desc)

        editando["id"] = id_cat
        titulo_form.config(text=f"Editando: {nombre}")
        boton_guardar.config(text="ACTUALIZAR CATEGORÍA")
        boton_cancelar.pack(fill="x", pady=(10, 0))
        label_estado.config(text="")

    def eliminar_seleccionada():
        if rol.lower() != "admin":
            messagebox.showwarning("Acceso restringido", "Solo un administrador puede eliminar categorías", parent=ventana)
            return
        seleccion = tabla.focus()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona una categoría de la tabla", parent=ventana)
            return
        id_cat, nombre = int(tabla.item(seleccion, "values")[0]), tabla.item(seleccion, "values")[1]

        if not messagebox.askyesno("Confirmar eliminación", f"¿Eliminar la categoría '{nombre}'?\nLos productos asociados quedarán sin categoría.", parent=ventana):
            return

        conn = conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE productos SET id_categoria = NULL WHERE id_categoria = %s", (id_cat,))
            cursor.execute("DELETE FROM categorias WHERE id_categoria = %s", (id_cat,))
            conn.commit()
            messagebox.showinfo("Éxito", f"Categoría '{nombre}' eliminada", parent=ventana)
            limpiar_formulario()
            cargar_categorias()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudo eliminar\n{e}", parent=ventana)
        finally:
            cursor.close()
            conn.close()

    acciones_frame = tk.Frame(derecha, bg=COLOR_TARJETA)
    acciones_frame.pack(fill="x", pady=(15, 0))

    boton_editar = tk.Button(acciones_frame, text="✏️ Editar seleccionada", font=("Segoe UI", 10, "bold"), bg=COLOR_INPUT, fg=COLOR_TEXTO,
                             relief="flat", cursor="hand2", padx=15, pady=8, command=editar_seleccionada)
    boton_editar.pack(side="left", padx=(0, 10))

    boton_eliminar = tk.Button(acciones_frame, text="🗑️ Eliminar seleccionada", font=("Segoe UI", 10, "bold"), bg=COLOR_INPUT, fg=COLOR_ROJO,
                               relief="flat", cursor="hand2", padx=15, pady=8, command=eliminar_seleccionada)
    boton_eliminar.pack(side="left")

    cargar_categorias()
    return ventana
