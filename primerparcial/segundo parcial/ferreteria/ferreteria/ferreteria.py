# ==========================================
# SISTEMA DE FERRETERIA
# Programacion Orientada a Objetos
# (Version adaptada para funcionar como backend web)
# ==========================================

# ---------- CLASE PRODUCTO ----------

class Producto:
    def __init__(self, codigo, nombre, categoria, precio, stock,
                 descripcion="", imagen=""):
        self.codigo = codigo
        self.nombre = nombre
        self.categoria = categoria
        self.precio = precio
        self.stock = stock
        self.descripcion = descripcion
        self.imagen = imagen

    def mostrar_datos(self):
        print("\n---------------------------")
        print(f"Codigo: {self.codigo}")
        print(f"Nombre: {self.nombre}")
        print(f"Categoria: {self.categoria}")
        print(f"Precio: L. {self.precio:.2f}")
        print(f"Stock: {self.stock}")
        print("---------------------------")

    def actualizar_stock(self, cantidad):
        self.stock += cantidad

    def to_dict(self):
        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "categoria": self.categoria,
            "precio": self.precio,
            "stock": self.stock,
            "descripcion": self.descripcion,
            "imagen": self.imagen,
        }


# ---------- CLASE USUARIO ----------

class Usuario:
    def __init__(self, nombre):
        self.nombre = nombre

    def mostrar_info(self):
        print(f"Usuario: {self.nombre}")

    def tipo(self):
        return "Usuario"

    def to_dict(self):
        return {"nombre": self.nombre, "tipo": self.tipo()}


# ---------- HERENCIA ----------

class Administrador(Usuario):
    def __init__(self, nombre):
        super().__init__(nombre)

    def mostrar_info(self):
        print(f"Administrador: {self.nombre}")

    def tipo(self):
        return "Administrador"


class Cajero(Usuario):
    def __init__(self, nombre):
        super().__init__(nombre)

    def mostrar_info(self):
        print(f"Cajero: {self.nombre}")

    def tipo(self):
        return "Cajero"


# ---------- CLASE VENTA ----------

class Venta:
    ISV = 0.15

    def __init__(self, producto, cantidad):
        self.producto = producto
        self.cantidad = cantidad
        self.subtotal = producto.precio * cantidad
        self.impuesto = self.subtotal * Venta.ISV
        self.total = self.subtotal + self.impuesto

    def mostrar_factura(self):
        print("\n========== FACTURA ==========")
        print(f"Producto : {self.producto.nombre}")
        print(f"Cantidad : {self.cantidad}")
        print(f"Precio U.: L. {self.producto.precio:.2f}")
        print(f"Subtotal : L. {self.subtotal:.2f}")
        print(f"ISV 15%  : L. {self.impuesto:.2f}")
        print(f"TOTAL    : L. {self.total:.2f}")
        print("=============================")

    def to_dict(self):
        return {
            "producto": self.producto.nombre,
            "codigo": self.producto.codigo,
            "cantidad": self.cantidad,
            "precio_unitario": self.producto.precio,
            "subtotal": round(self.subtotal, 2),
            "impuesto": round(self.impuesto, 2),
            "total": round(self.total, 2),
        }


# ---------- CLASE FERRETERIA ----------

class Ferreteria:
    def __init__(self):
        self.productos = []
        self.ventas = []
        self.usuarios = []

    # -------------------------
    # PRODUCTOS
    # -------------------------

    def agregar_producto(self, codigo, nombre, categoria, precio, stock,
                          descripcion="", imagen=""):
        if self.buscar_producto(codigo) is not None:
            raise ValueError(f"Ya existe un producto con el codigo {codigo}")

        producto = Producto(codigo, nombre, categoria, precio, stock,
                             descripcion, imagen)
        self.productos.append(producto)
        return producto

    def mostrar_inventario(self):
        return self.productos

    def buscar_producto(self, codigo):
        for producto in self.productos:
            if producto.codigo == codigo:
                return producto
        return None

    def entrada_inventario(self, codigo, cantidad):
        producto = self.buscar_producto(codigo)
        if producto is None:
            raise ValueError("Producto no encontrado.")
        producto.actualizar_stock(cantidad)
        return producto

    # -------------------------
    # VENTAS
    # -------------------------

    def registrar_venta(self, codigo, cantidad):
        producto = self.buscar_producto(codigo)

        if producto is None:
            raise ValueError("Producto no encontrado.")

        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor a cero.")

        if cantidad > producto.stock:
            raise ValueError("Stock insuficiente.")

        producto.stock -= cantidad

        venta = Venta(producto, cantidad)
        self.ventas.append(venta)

        return venta

    # -------------------------
    # REPORTES
    # -------------------------

    def reporte_ventas(self):
        total_general = sum(venta.total for venta in self.ventas)
        return self.ventas, round(total_general, 2)

    # -------------------------
    # USUARIOS
    # -------------------------

    def agregar_usuario(self, tipo, nombre):
        tipo = tipo.strip().lower()

        if tipo == "administrador":
            usuario = Administrador(nombre)
        elif tipo == "cajero":
            usuario = Cajero(nombre)
        else:
            raise ValueError("Tipo de usuario invalido.")

        self.usuarios.append(usuario)
        return usuario

    def mostrar_usuarios(self):
        return self.usuarios

    # -------------------------
    # MENU (modo consola original, opcional)
    # -------------------------

    def menu(self):
        while True:
            print("\n")
            print("===================================")
            print("      SISTEMA DE FERRETERIA")
            print("===================================")
            print("1. Agregar producto")
            print("2. Mostrar inventario")
            print("3. Buscar producto")
            print("4. Registrar venta")
            print("5. Entrada de inventario")
            print("6. Reporte de ventas")
            print("7. Registrar usuario")
            print("8. Mostrar usuarios")
            print("9. Salir")
            print("===================================")

            opcion = input("Seleccione una opcion: ")

            if opcion == "1":
                codigo = input("Codigo: ")
                nombre = input("Nombre: ")
                categoria = input("Categoria: ")
                precio = float(input("Precio: "))
                stock = int(input("Stock inicial: "))
                self.agregar_producto(codigo, nombre, categoria, precio, stock)
                print("Producto agregado correctamente.")

            elif opcion == "2":
                if not self.productos:
                    print("No hay productos registrados.")
                for producto in self.productos:
                    producto.mostrar_datos()

            elif opcion == "3":
                codigo = input("Codigo del producto: ")
                producto = self.buscar_producto(codigo)
                if producto:
                    producto.mostrar_datos()
                else:
                    print("Producto no encontrado.")

            elif opcion == "4":
                codigo = input("Codigo del producto: ")
                cantidad = int(input("Cantidad a vender: "))
                try:
                    venta = self.registrar_venta(codigo, cantidad)
                    print("Venta realizada con exito.")
                    venta.mostrar_factura()
                except ValueError as e:
                    print(e)

            elif opcion == "5":
                codigo = input("Codigo del producto: ")
                cantidad = int(input("Cantidad a agregar: "))
                try:
                    self.entrada_inventario(codigo, cantidad)
                    print("Inventario actualizado.")
                except ValueError as e:
                    print(e)

            elif opcion == "6":
                ventas, total = self.reporte_ventas()
                if not ventas:
                    print("No existen ventas registradas.")
                else:
                    print("\n===== REPORTE DE VENTAS =====")
                    for venta in ventas:
                        print(
                            f"{venta.producto.nombre} | "
                            f"Cantidad: {venta.cantidad} | "
                            f"Total: L. {venta.total:.2f}"
                        )
                    print(f"\nTOTAL VENDIDO: L. {total:.2f}")

            elif opcion == "7":
                print("\n1. Administrador")
                print("2. Cajero")
                op = input("Seleccione tipo: ")
                nombre = input("Nombre: ")
                tipo = "administrador" if op == "1" else "cajero"
                try:
                    self.agregar_usuario(tipo, nombre)
                    print("Usuario registrado correctamente.")
                except ValueError as e:
                    print(e)

            elif opcion == "8":
                if not self.usuarios:
                    print("No hay usuarios registrados.")
                for usuario in self.usuarios:
                    usuario.mostrar_info()

            elif opcion == "9":
                print("Gracias por utilizar el sistema.")
                break

            else:
                print("Opcion invalida.")


# Si se ejecuta este archivo directamente, sigue funcionando como
# el programa de consola original.
if __name__ == "__main__":
    ferreteria = Ferreteria()

    ferreteria.agregar_producto("001", "Martillo", "Herramientas", 150, 20)
    ferreteria.agregar_producto("002", "Pintura Blanca", "Pinturas", 350, 15)
    ferreteria.agregar_producto("003", "Cemento", "Materiales", 220, 30)

    ferreteria.menu()
