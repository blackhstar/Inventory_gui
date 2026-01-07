import sqlite3

class InventarioDB:
    def __init__(self):
        self.conexion = sqlite3.connect("inventario.db")
        self.crear_tabla()

    def crear_tabla(self):
        cursor = self.conexion.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                categoria TEXT,
                cantidad INTEGER DEFAULT 0,
                precio REAL
            )
        ''')
        self.conexion.commit()

    def insertar_producto(self, nombre, categoria, cantidad, precio):
        try:
            cursor = self.conexion.cursor()
            cursor.execute("""
                INSERT INTO productos (nombre, categoria, cantidad, precio) 
                VALUES (?, ?, ?, ?)
            """, (nombre, categoria, cantidad, precio))
            self.conexion.commit()
            return True
        except Exception as e:
            print(f"Error al insertar: {e}")
            return False

    def obtener_productos(self):
        cursor = self.conexion.cursor()
        cursor.execute("SELECT * FROM productos")
        return cursor.fetchall()

    def eliminar_producto(self, producto_id):
        try:
            cursor = self.conexion.cursor()
            cursor.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
            self.conexion.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar: {e}")
            return False

    def buscar_productos(self, termino):
        cursor = self.conexion.cursor()
        query = "SELECT * FROM productos WHERE nombre LIKE ?"
        cursor.execute(query, (f"%{termino}%",))
        return cursor.fetchall()