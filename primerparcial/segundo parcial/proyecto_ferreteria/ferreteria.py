# ==========================================
# SISTEMA DE FERRETERIA
# Programacion Orientada a Objetos
# ==========================================

# ---------- CLASE PRODUCTO ----------

class Producto:
    def __init__(self, codigo, nombre, categoria, precio, stock):
        self.codigo = codigo
        self.nombre = nombre
        self.categoria = categoria
        self.precio = precio
        self.stock = stock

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


# ---------- CLASE USUARIO ----------

class Usuario:
    def __init__(self, nombre):
        self.nombre = nombre

    def mostrar_info(self):
        print(f"Usuario: {self.nombre}")


# ---------- HERENCIA ----------

class Administrador(Usuario):
    def __init__(self, nombre):
        super().__init__(nombre)

    def mostrar_info(self):
        print(f"Administrador: {self.nombre}")


class Cajero(Usuario):
    def __init__(self, nombre):
        super().__init__(nombre)

    def mostrar_info(self):
        print(f"Cajero: {self.nombre}")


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


# ---------- CLASE FERRETERIA ----------

class Ferreteria:
    def __init__(self):
        self.productos = []
        self.ventas = []
        self.usuarios = []

    # -------------------------
    # PRODUCTOS
    # -------------------------

    def agregar_producto(self):
        print("\n=== AGREGAR PRODUCTO ===")

        codigo = input("Codigo: ")
        nombre = input("Nombre: ")
        categoria = input("Categoria: ")
        precio = float(input("Precio: "))
        stock = int(input("Stock inicial: "))

        producto = Producto(
            codigo,
            nombre,
            categoria,
            precio,
            stock
        )

        self.productos.append(producto)

        print("Producto agregado correctamente.")

    def mostrar_inventario(self):

        if len(self.productos) == 0:
            print("No hay productos registrados.")
            return

        print("\n===== INVENTARIO =====")

        for producto in self.productos:
            producto.mostrar_datos()

    def buscar_producto(self, codigo):

        for producto in self.productos:
            if producto.codigo == codigo:
                return producto

        return None

    def entrada_inventario(self):

        codigo = input("Codigo del producto: ")

        producto = self.buscar_producto(codigo)

        if producto:

            cantidad = int(input("Cantidad a agregar: "))

            producto.actualizar_stock(cantidad)

            print("Inventario actualizado.")

        else:
            print("Producto no encontrado.")

    # -------------------------
    # VENTAS
    # -------------------------

    def registrar_venta(self):

        codigo = input("Codigo del producto: ")

        producto = self.buscar_producto(codigo)

        if producto is None:
            print("Producto no encontrado.")
            return

        cantidad = int(input("Cantidad a vender: "))

        if cantidad > producto.stock:
            print("Stock insuficiente.")
            return

        producto.stock -= cantidad

        venta = Venta(producto, cantidad)

        self.ventas.append(venta)

        print("Venta realizada con exito.")

        venta.mostrar_factura()

    # -------------------------
    # REPORTES
    # -------------------------

    def reporte_ventas(self):

        if len(self.ventas) == 0:
            print("No existen ventas registradas.")
            return

        total_general = 0

        print("\n===== REPORTE DE VENTAS =====")

        for venta in self.ventas:

            print(
                f"{venta.producto.nombre} | "
                f"Cantidad: {venta.cantidad} | "
                f"Total: L. {venta.total:.2f}"
            )

            total_general += venta.total

        print("\n---------------------------")
        print(f"TOTAL VENDIDO: L. {total_general:.2f}")
        print("---------------------------")

    # -------------------------
    # USUARIOS
    # -------------------------

    def agregar_usuario(self):

        print("\n1. Administrador")
        print("2. Cajero")

        opcion = input("Seleccione tipo: ")

        nombre = input("Nombre: ")

        if opcion == "1":
            usuario = Administrador(nombre)

        elif opcion == "2":
            usuario = Cajero(nombre)

        else:
            print("Opcion invalida.")
            return

        self.usuarios.append(usuario)

        print("Usuario registrado correctamente.")

    def mostrar_usuarios(self):

        if len(self.usuarios) == 0:
            print("No hay usuarios registrados.")
            return

        print("\n===== USUARIOS =====")

        for usuario in self.usuarios:
            usuario.mostrar_info()

    # -------------------------
    # MENU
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
                self.agregar_producto()

            elif opcion == "2":
                self.mostrar_inventario()

            elif opcion == "3":

                codigo = input("Codigo del producto: ")

                producto = self.buscar_producto(codigo)

                if producto:
                    producto.mostrar_datos()
                else:
                    print("Producto no encontrado.")

            elif opcion == "4":
                self.registrar_venta()

            elif opcion == "5":
                self.entrada_inventario()

            elif opcion == "6":
                self.reporte_ventas()

            elif opcion == "7":
                self.agregar_usuario()

            elif opcion == "8":
                self.mostrar_usuarios()

            elif opcion == "9":
                print("Gracias por utilizar el sistema.")
                break

            else:
                print("Opcion invalida.")


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

ferreteria = Ferreteria()

# Productos de ejemplo

ferreteria.productos.append(
    Producto("001", "Martillo", "Herramientas", 150, 20)
)

ferreteria.productos.append(
    Producto("002", "Pintura Blanca", "Pinturas", 350, 15)
)

ferreteria.productos.append(
    Producto("003", "Cemento", "Materiales", 220, 30)
)

# Inicio del sistema

ferreteria.menu()