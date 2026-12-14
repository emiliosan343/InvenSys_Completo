import tkinter as tk
from tkinter import messagebox
import psycopg2
import bcrypt
import re
from conexion import conectar, inicializar_bd
from menu import abrir_menu

COLOR_FONDO = "#0f0f1a"
COLOR_TARJETA = "#1a1a2e"
COLOR_ACENTO = "#6c5ce7"
COLOR_ACENTO_HOVER = "#5a4bd6"
COLOR_TEXTO = "#ffffff"
COLOR_SUBTEXTO = "#9090a8"
COLOR_INPUT = "#252540"


def centrar_ventana(ventana, ancho, alto):
    ventana.update_idletasks()
    x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
    y = (ventana.winfo_screenheight() // 2) - (alto // 2)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


def main():
    try:
        inicializar_bd()
    except psycopg2.OperationalError as e:
        root_err = tk.Tk()
        root_err.withdraw()
        messagebox.showerror(
            "Error de conexión",
            f"No se pudo conectar con PostgreSQL.\nVerifica que el servicio esté activo y la base 'inventario' exista.\n\nDetalle: {e}"
        )
        root_err.destroy()
        return
    except Exception as e:
        root_err = tk.Tk()
        root_err.withdraw()
        messagebox.showerror("Error inicial", f"Error al verificar la base de datos:\n{e}")
        root_err.destroy()
        return

    ventana = tk.Tk()
    ventana.title("Sistema de Inventario - InvenSys")
    ventana.attributes("-fullscreen", True)
    ventana.configure(bg=COLOR_FONDO)
    ventana.bind("<Escape>", lambda e: ventana.attributes("-fullscreen", False))

    def validar_login(event=None):
        usuario = entry_usuario.get().strip()
        contrasena = entry_contrasena.get()

        if not usuario or not contrasena:
            messagebox.showwarning("Campos vacíos", "Completa usuario y contraseña")
            return

        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute("SELECT id_usuario, nombre, rol, contrasena FROM usuarios WHERE usuario = %s", (usuario,))
            resultado = cursor.fetchone()
            cursor.close()
            conn.close()
        except psycopg2.OperationalError:
            messagebox.showerror("Error de conexión", "No se pudo conectar a la base de datos PostgreSQL")
            return
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error al iniciar sesión:\n{e}")
            return

        if resultado:
            id_usuario, nombre, rol, hash_guardado = resultado
            try:
                valido = bcrypt.checkpw(contrasena.encode("utf-8"), hash_guardado.encode("utf-8"))
            except ValueError:
                valido = False

            if valido:
                entry_contrasena.delete(0, "end")
                ventana.withdraw()
                abrir_menu(ventana, id_usuario, nombre, rol)
                return

        messagebox.showerror("Error", "Usuario o contraseña incorrectos")

    def abrir_registro():
        registro = tk.Toplevel(ventana)
        registro.title("Crear Usuario")
        registro.configure(bg=COLOR_FONDO)
        centrar_ventana(registro, 430, 580)
        registro.grab_set()

        tarjeta = tk.Frame(registro, bg=COLOR_TARJETA, padx=40, pady=35)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(tarjeta, text="Crear Cuenta", font=("Segoe UI", 22, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(pady=(0, 5))
        tk.Label(tarjeta, text="Regístrate para continuar", font=("Segoe UI", 10), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(pady=(0, 20))

        tk.Label(tarjeta, text="NOMBRE COMPLETO", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
        entry_nombre = tk.Entry(tarjeta, font=("Segoe UI", 12), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat", width=28)
        entry_nombre.pack(pady=(5, 12), ipady=8)
        entry_nombre.focus()

        tk.Label(tarjeta, text="USUARIO", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
        entry_nuevo_usuario = tk.Entry(tarjeta, font=("Segoe UI", 12), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat", width=28)
        entry_nuevo_usuario.pack(pady=(5, 12), ipady=8)

        tk.Label(tarjeta, text="CONTRASEÑA", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
        entry_nueva_contrasena = tk.Entry(tarjeta, font=("Segoe UI", 12), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat", width=28, show="*")
        entry_nueva_contrasena.pack(pady=(5, 12), ipady=8)

        tk.Label(tarjeta, text="CONFIRMAR CONTRASEÑA", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
        entry_confirmar = tk.Entry(tarjeta, font=("Segoe UI", 12), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat", width=28, show="*")
        entry_confirmar.pack(pady=(5, 8), ipady=8)

        tk.Label(tarjeta, text="Mínimo 8 caracteres, 1 mayúscula y 1 número", font=("Segoe UI", 8), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(pady=(0, 20))

        def guardar_usuario(event=None):
            nombre = entry_nombre.get().strip()
            usuario = entry_nuevo_usuario.get().strip()
            contrasena = entry_nueva_contrasena.get()
            confirmar = entry_confirmar.get()

            if not nombre or not usuario or not contrasena or not confirmar:
                messagebox.showwarning("Campos vacíos", "Completa todos los campos", parent=registro)
                return

            if contrasena != confirmar:
                messagebox.showwarning("Error", "Las contraseñas no coinciden", parent=registro)
                return

            if len(contrasena) < 8 or not re.search(r"[A-Z]", contrasena) or not re.search(r"[0-9]", contrasena):
                messagebox.showwarning("Contraseña débil", "Debe tener mínimo 8 caracteres, una mayúscula y un número", parent=registro)
                return

            hash_contrasena = bcrypt.hashpw(contrasena.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

            conn = None
            cursor = None
            try:
                conn = conectar()
                cursor = conn.cursor()
                # Si es el primer usuario del sistema, se asigna rol 'admin' automáticamente
                cursor.execute("SELECT COUNT(*) FROM usuarios")
                total_usuarios = cursor.fetchone()[0]
                rol_asignado = "admin" if total_usuarios == 0 else "vendedor"

                cursor.execute(
                    "INSERT INTO usuarios (nombre, usuario, contrasena, rol) VALUES (%s, %s, %s, %s)",
                    (nombre, usuario, hash_contrasena, rol_asignado)
                )
                conn.commit()
                messagebox.showinfo(
                    "Éxito",
                    f"Usuario creado correctamente con rol: {rol_asignado.upper()}",
                    parent=registro
                )
                registro.destroy()
            except psycopg2.errors.UniqueViolation:
                if conn:
                    conn.rollback()
                messagebox.showerror("Error", "Ese nombre de usuario ya existe", parent=registro)
            except psycopg2.OperationalError:
                messagebox.showerror("Error de conexión", "No se pudo conectar a PostgreSQL", parent=registro)
            except Exception as e:
                if conn:
                    conn.rollback()
                messagebox.showerror("Error", f"No se pudo crear el usuario:\n{e}", parent=registro)
            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

        entry_confirmar.bind("<Return>", guardar_usuario)

        boton = tk.Button(tarjeta, text="CREAR CUENTA", font=("Segoe UI", 11, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                          relief="flat", width=25, pady=10, cursor="hand2", command=guardar_usuario)
        boton.pack()
        boton.bind("<Enter>", lambda e: boton.config(bg=COLOR_ACENTO_HOVER))
        boton.bind("<Leave>", lambda e: boton.config(bg=COLOR_ACENTO))

    tarjeta = tk.Frame(ventana, bg=COLOR_TARJETA, padx=50, pady=50)
    tarjeta.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(tarjeta, text="📦", font=("Segoe UI", 40), bg=COLOR_TARJETA, fg=COLOR_ACENTO).pack()
    tk.Label(tarjeta, text="Sistema de Inventario", font=("Segoe UI", 24, "bold"), bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(pady=(5, 5))
    tk.Label(tarjeta, text="Inicia sesión para continuar", font=("Segoe UI", 11), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(pady=(0, 30))

    tk.Label(tarjeta, text="USUARIO", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
    entry_usuario = tk.Entry(tarjeta, font=("Segoe UI", 12), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat", width=30)
    entry_usuario.pack(pady=(5, 15), ipady=8)
    entry_usuario.focus()

    tk.Label(tarjeta, text="CONTRASEÑA", font=("Segoe UI", 8, "bold"), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO).pack(anchor="w")
    entry_contrasena = tk.Entry(tarjeta, font=("Segoe UI", 12), bg=COLOR_INPUT, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO, relief="flat", width=30, show="*")
    entry_contrasena.pack(pady=(5, 30), ipady=8)

    entry_usuario.bind("<Return>", lambda e: entry_contrasena.focus())
    entry_contrasena.bind("<Return>", validar_login)

    boton_entrar = tk.Button(tarjeta, text="INICIAR SESIÓN", font=("Segoe UI", 12, "bold"), bg=COLOR_ACENTO, fg=COLOR_TEXTO,
                             relief="flat", width=27, pady=12, cursor="hand2", command=validar_login)
    boton_entrar.pack()
    boton_entrar.bind("<Enter>", lambda e: boton_entrar.config(bg=COLOR_ACENTO_HOVER))
    boton_entrar.bind("<Leave>", lambda e: boton_entrar.config(bg=COLOR_ACENTO))

    tk.Button(tarjeta, text="¿No tienes cuenta? Crear una", font=("Segoe UI", 9), bg=COLOR_TARJETA, fg=COLOR_SUBTEXTO,
              relief="flat", cursor="hand2", command=abrir_registro).pack(pady=(20, 0))

    tk.Button(tarjeta, text="Salir del sistema", font=("Segoe UI", 9), bg=COLOR_TARJETA, fg="#ff5c5c",
              relief="flat", cursor="hand2", command=ventana.destroy).pack(pady=(8, 0))

    ventana.mainloop()


if __name__ == "__main__":
    main()
