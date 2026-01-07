import pandas as pd
import customtkinter as ctk
from tkinter import messagebox, ttk
from database.db_manager import InventarioDB

class AppInventario(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.db = InventarioDB()

        self.title("Sistema de Inventario by BlackhStar")
        self.geometry("900x600")
        ctk.set_appearance_mode("dark")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # sidebar descartado
        #self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        #self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.main_content = ctk.CTkFrame(self)
        self.main_content.grid(row=0, column=1, padx=20, pady=10, sticky="nsew")

        self.label_form = ctk.CTkLabel(self.main_content, text="Registrar Nuevo Producto", font=("Arial", 20, "bold"))
        self.label_form.pack(pady=10)

        self.entry_nombre = ctk.CTkEntry(self.main_content, placeholder_text="Nombre del producto", width=300)
        self.entry_nombre.pack(pady=10)

        self.entry_cat = ctk.CTkEntry(self.main_content, placeholder_text="Categoría", width=300)
        self.entry_cat.pack(pady=10)

        self.entry_cant = ctk.CTkEntry(self.main_content, placeholder_text="Cantidad (ej: 10)", width=300)
        self.entry_cant.pack(pady=10)

        self.entry_precio = ctk.CTkEntry(self.main_content, placeholder_text="Precio (ej: 150.50)", width=300)
        self.entry_precio.pack(pady=10)

        self.btn_guardar = ctk.CTkButton(self.main_content, text="Guardar en Inventario", 
                                        fg_color="#2ecc71", hover_color="#27ae60",
                                        command=self.guardar_datos)
        self.btn_guardar.pack(pady=10)

        self.frame_acciones = ctk.CTkFrame(self.main_content)
        self.frame_acciones.pack(pady=10, fill="x")

        self.btn_eliminar = ctk.CTkButton(self.frame_acciones, text="Eliminar Seleccionado", 
                                         fg_color="#e74c3c", hover_color="#c0392b",
                                         command=self.eliminar_datos)
        self.btn_eliminar.pack(side="left", padx=10)

        self.btn_exportar = ctk.CTkButton(self.frame_acciones, text="Exportar a CSV", 
                                         fg_color="#3498db", hover_color="#2980b9",
                                         command=self.exportar_a_csv)
        self.btn_exportar.pack(side="left", padx=10)

        self.label_tabla = ctk.CTkLabel(self.main_content, text="Inventario Actual", font=("Arial", 16, "bold"))
        self.label_tabla.pack(pady=(10, 10))

        self.frame_busqueda = ctk.CTkFrame(self.main_content)
        self.frame_busqueda.pack(pady=10, fill="x")

        self.label_buscar = ctk.CTkLabel(self.frame_busqueda, text="🔍 Buscar producto:")
        self.label_buscar.pack(side="left", padx=10)

        self.entry_busqueda = ctk.CTkEntry(self.frame_busqueda, placeholder_text="Escribe el nombre...", width=250)
        self.entry_busqueda.pack(side="left", padx=10)
        
        self.entry_busqueda.bind("<KeyRelease>", self.filtrar_tabla)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", 
                        background="#2b2b2b", 
                        foreground="white", 
                        rowheight=25, 
                        fieldbackground="#2b2b2b",
                        borderidwidth=0)
        style.map("Treeview", background=[('selected', '#3498db')])

        self.tabla_container = ctk.CTkFrame(self.main_content)
        self.tabla_container.pack(fill="both", expand=True, padx=10, pady=10)

        self.tabla = ttk.Treeview(self.tabla_container, columns=("ID", "Nombre", "Categoría", "Stock", "Precio"), show="headings")
        
        self.tabla.heading("ID", text="ID")
        self.tabla.heading("Nombre", text="Nombre")
        self.tabla.heading("Categoría", text="Categoría")
        self.tabla.heading("Stock", text="Stock")
        self.tabla.heading("Precio", text="Precio")

        self.tabla.column("ID", width=50, anchor="center")
        self.tabla.column("Stock", width=80, anchor="center")
        self.tabla.column("Precio", width=100, anchor="center")
        
        self.tabla.pack(side="left", fill="both", expand=True)

        self.scrollbar = ctk.CTkScrollbar(self.tabla_container, orientation="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")

        self.actualizar_tabla()

    def guardar_datos(self):
        nombre = self.entry_nombre.get()
        categoria = self.entry_cat.get()
        cantidad = self.entry_cant.get()
        precio = self.entry_precio.get()

        if not (nombre and cantidad and precio):
            messagebox.showwarning("Atención", "Por favor llena los campos obligatorios")
            return

        try:
            exito = self.db.insertar_producto(nombre, categoria, int(cantidad), float(precio))
            if exito:
                messagebox.showinfo("Éxito", f"Producto '{nombre}' agregado correctamente")
                self.limpiar_campos()
            else:
                messagebox.showerror("Error", "No se pudo guardar en la base de datos")
        except ValueError:
            messagebox.showerror("Error", "Cantidad y Precio deben ser números")
        
        self.actualizar_tabla()

    def limpiar_campos(self):
        self.entry_nombre.delete(0, 'end')
        self.entry_cat.delete(0, 'end')
        self.entry_cant.delete(0, 'end')
        self.entry_precio.delete(0, 'end')

    def eliminar_datos(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Por favor selecciona un producto de la tabla")
            return

        item = self.tabla.item(seleccion)
        producto_id = item['values'][0]
        nombre = item['values'][1]

        confirmar = messagebox.askyesno("Confirmar", f"¿Estás seguro de eliminar '{nombre}'?")
        
        if confirmar:
            if self.db.eliminar_producto(producto_id):
                messagebox.showinfo("Éxito", "Producto eliminado")
                self.actualizar_tabla()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el producto")

    def exportar_a_csv(self):
        productos = self.db.obtener_productos()
        if not productos:
            messagebox.showwarning("Vacío", "No hay datos para exportar")
            return

        columnas = ["ID", "Nombre", "Categoría", "Stock", "Precio"]
        df = pd.DataFrame(productos, columns=columnas)
        
        try:
            nombre_archivo = "inventario_exportado.csv"
            df.to_csv(nombre_archivo, index=False, encoding='utf-8-sig')
            messagebox.showinfo("Éxito", f"Datos exportados como: {nombre_archivo}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar: {e}")

    def actualizar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        
        productos = self.db.obtener_productos()
        for p in productos:
            self.tabla.insert("", "end", values=p)

    def filtrar_tabla(self, event):
        termino = self.entry_busqueda.get()
        
        for item in self.tabla.get_children():
            self.tabla.delete(item)
            
        productos = self.db.buscar_productos(termino)
        
        for p in productos:
            self.tabla.insert("", "end", values=p)

if __name__ == "__main__":
    app = AppInventario()
    app.mainloop()