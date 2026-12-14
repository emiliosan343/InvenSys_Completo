import os
import psycopg2


def conectar():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "inventario"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "admin123"),
        port=os.getenv("DB_PORT", "5432"),
        client_encoding="utf8"
    )
    return conn


def inicializar_bd():
    """Garantiza que todas las tablas y columnas requeridas existan sin alterar datos previos."""
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id_usuario SERIAL PRIMARY KEY,
                nombre VARCHAR(120) NOT NULL,
                usuario VARCHAR(60) UNIQUE NOT NULL,
                contrasena VARCHAR(255) NOT NULL,
                rol VARCHAR(30) NOT NULL DEFAULT 'vendedor'
            );

            CREATE TABLE IF NOT EXISTS categorias (
                id_categoria SERIAL PRIMARY KEY,
                nombre VARCHAR(100) UNIQUE NOT NULL,
                descripcion TEXT
            );

            CREATE TABLE IF NOT EXISTS proveedores (
                id_proveedor SERIAL PRIMARY KEY,
                nombre VARCHAR(120) UNIQUE NOT NULL,
                telefono VARCHAR(30),
                correo VARCHAR(120),
                direccion TEXT
            );

            CREATE TABLE IF NOT EXISTS clientes (
                id_cliente SERIAL PRIMARY KEY,
                nombre VARCHAR(120) NOT NULL,
                telefono VARCHAR(30),
                correo VARCHAR(120),
                direccion TEXT
            );

            CREATE TABLE IF NOT EXISTS productos (
                id_producto SERIAL PRIMARY KEY,
                nombre VARCHAR(150) NOT NULL,
                descripcion TEXT,
                precio_venta NUMERIC(10, 2) NOT NULL,
                precio_compra NUMERIC(10, 2),
                stock INTEGER NOT NULL DEFAULT 0,
                stock_minimo INTEGER NOT NULL DEFAULT 5,
                id_categoria INTEGER REFERENCES categorias(id_categoria) ON DELETE SET NULL,
                id_proveedor INTEGER REFERENCES proveedores(id_proveedor) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS ventas (
                id_venta SERIAL PRIMARY KEY,
                id_usuario INTEGER REFERENCES usuarios(id_usuario) ON DELETE SET NULL,
                id_cliente INTEGER REFERENCES clientes(id_cliente) ON DELETE SET NULL,
                total NUMERIC(10, 2) NOT NULL,
                fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS detalle_ventas (
                id_detalle SERIAL PRIMARY KEY,
                id_venta INTEGER REFERENCES ventas(id_venta) ON DELETE CASCADE,
                id_producto INTEGER REFERENCES productos(id_producto) ON DELETE RESTRICT,
                cantidad INTEGER NOT NULL,
                precio_unitario NUMERIC(10, 2) NOT NULL,
                subtotal NUMERIC(10, 2) NOT NULL
            );

            CREATE TABLE IF NOT EXISTS movimientos_inventario (
                id_movimiento SERIAL PRIMARY KEY,
                id_producto INTEGER REFERENCES productos(id_producto) ON DELETE CASCADE,
                tipo_movimiento VARCHAR(30) NOT NULL,
                cantidad INTEGER NOT NULL,
                motivo TEXT,
                id_usuario INTEGER REFERENCES usuarios(id_usuario) ON DELETE SET NULL,
                fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Migraciones seguras para bases de datos ya creadas previamente
        alter_statements = [
            "ALTER TABLE proveedores ADD COLUMN IF NOT EXISTS telefono VARCHAR(30);",
            "ALTER TABLE proveedores ADD COLUMN IF NOT EXISTS correo VARCHAR(120);",
            "ALTER TABLE proveedores ADD COLUMN IF NOT EXISTS direccion TEXT;",
            "ALTER TABLE clientes ADD COLUMN IF NOT EXISTS telefono VARCHAR(30);",
            "ALTER TABLE clientes ADD COLUMN IF NOT EXISTS correo VARCHAR(120);",
            "ALTER TABLE clientes ADD COLUMN IF NOT EXISTS direccion TEXT;",
            "ALTER TABLE ventas ADD COLUMN IF NOT EXISTS id_cliente INTEGER REFERENCES clientes(id_cliente) ON DELETE SET NULL;",
            "ALTER TABLE ventas ADD COLUMN IF NOT EXISTS fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;",
            "ALTER TABLE movimientos_inventario ADD COLUMN IF NOT EXISTS fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;"
        ]
        for stmt in alter_statements:
            cursor.execute(stmt)

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
