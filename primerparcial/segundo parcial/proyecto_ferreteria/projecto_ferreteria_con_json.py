# ==========================================
# SISTEMA DE FERRETERIA CON BASE DE DATOS JSON
# Programacion Orientada a Objetos
# ==========================================

import json
import os
from datetime import datetime


# El archivo JSON se guardara en la misma carpeta que este programa.
CARPETA_PROGRAMA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_DATOS = os.path.join(CARPETA_PROGRAMA, "datos_ferreteria.json")


# ---------- CLASE PRODUCTO ----------

class Producto:
    def __init__(self, codigo, nombre, categoria, precio, stock,
                 descripcion="", imagen=""):
        self.codigo = str(codigo)
        self.nombre = nombre
        self.categoria = categoria
        self.precio = float(precio)
        self.stock = int(stock)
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
        self.stock += int(cantidad)

    def to_dict(self):
        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "categoria": self.categoria,
            "precio": self.precio,
            "stock": self.stock,
            "descripcion": self.descripcion,
            "imagen": self.imagen
        }

    @classmethod
    def from_dict(cls, datos):
        return cls(
            datos["codigo"],
            datos["nombre"],
            datos["categoria"],
            datos["precio"],
            datos["stock"],
            datos.get("descripcion", ""),
            datos.get("imagen", "")
        )


# ---------- CLASE USUARIO ----------

class Usuario:
    def __init__(self, nombre):
        self.nombre = nombre

    def mostrar_info(self):
        print(f"Usuario: {self.nombre}")

    def tipo(self):
        return "Usuario"

    def to_dict(self):
        return {
            "nombre": self.nombre,
            "tipo": self.tipo()
        }


# ---------- HERENCIA ----------

class Administrador(Usuario):
    def mostrar_info(self):
        print(f"Administrador: {self.nombre}")

    def tipo(self):
        return "Administrador"


class Cajero(Usuario):
    def mostrar_info(self):
        print(f"Cajero: {self.nombre}")

    def tipo(self):
        return "Cajero"


# ---------- CLASE VENTA ----------

class Venta:
    ISV = 0.15

    def __init__(self, producto, cantidad, fecha=None, precio_unitario=None):
        self.producto = producto
        self.cantidad = int(cantidad)

        # Se guarda el precio que tenia el producto al realizar la venta.
        # Asi, una venta anterior no cambia si luego cambia el precio.
        if precio_unitario is None:
            self.precio_unitario = float(producto.precio)
        else:
            self.precio_unitario = float(precio_unitario)

        self.subtotal = self.precio_unitario * self.cantidad
        self.impuesto = self.subtotal * Venta.ISV
        self.total = self.subtotal + self.impuesto

        if fecha is None:
            self.fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            self.fecha = fecha

    def mostrar_factura(self):
        print("\n========== FACTURA ==========")
        print(f"Fecha    : {self.fecha}")
        print(f"Producto : {self.producto.nombre}")
        print(f"Cantidad : {self.cantidad}")
        print(f"Precio U.: L. {self.precio_unitario:.2f}")
        print(f"Subtotal : L. {self.subtotal:.2f}")
        print(f"ISV 15%  : L. {self.impuesto:.2f}")
        print(f"TOTAL    : L. {self.total:.2f}")
        print("=============================")

    def to_dict(self):
        return {
            "fecha": self.fecha,
            "producto": self.producto.nombre,
            "codigo": self.producto.codigo,
            "cantidad": self.cantidad,
            "precio_unitario": round(self.precio_unitario, 2),
            "subtotal": round(self.subtotal, 2),
            "impuesto": round(self.impuesto, 2),
            "total": round(self.total, 2)
        }

    @classmethod
    def from_dict(cls, datos, producto):
        return cls(
            producto=producto,
            cantidad=datos["cantidad"],
            fecha=datos.get("fecha"),
            precio_unitario=datos.get("precio_unitario", producto.precio)
        )


# ---------- CLASE FERRETERIA ----------

class Ferreteria:
    def __init__(self, archivo_datos=ARCHIVO_DATOS):
        self.productos = []
        self.ventas = []
        self.usuarios = []
        self.archivo_datos = archivo_datos

        # Carga automaticamente la informacion al iniciar.
        self.cargar_datos()

    # -------------------------
    # BASE DE DATOS JSON
    # -------------------------

    def guardar_datos(self):
        datos = {
            "productos": [
                producto.to_dict() for producto in self.productos
            ],
            "usuarios": [
                usuario.to_dict() for usuario in self.usuarios
            ],
            "ventas": [
                venta.to_dict() for venta in self.ventas
            ]
        }

        with open(self.archivo_datos, "w", encoding="utf-8") as archivo:
            json.dump(
                datos,
                archivo,
                indent=4,
                ensure_ascii=False
            )

    def cargar_datos(self):
        if not os.path.exists(self.archivo_datos):
            # Crea una base de datos vacia la primera vez.
            self.guardar_datos()
            return

        try:
            with open(self.archivo_datos, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (json.JSONDecodeError, OSError) as error:
            print(f"No se pudo cargar la base de datos: {error}")
            return

        self.productos = []
        self.usuarios = []
        self.ventas = []

        for datos_producto in datos.get("productos", []):
            producto = Producto.from_dict(datos_producto)
            self.productos.append(producto)

        for datos_usuario in datos.get("usuarios", []):
            nombre = datos_usuario.get("nombre", "")
            tipo = datos_usuario.get("tipo", "").strip().lower()

            if tipo == "administrador":
                self.usuarios.append(Administrador(nombre))
            elif tipo == "cajero":
                self.usuarios.append(Cajero(nombre))

        for datos_venta in datos.get("ventas", []):
            codigo = str(datos_venta.get("codigo", ""))
            producto = self.buscar_producto(codigo)

            if producto is not None:
                venta = Venta.from_dict(datos_venta, producto)
                self.ventas.append(venta)

    # -------------------------
    # PRODUCTOS
    # -------------------------

    def agregar_producto(self, codigo, nombre, categoria, precio, stock,
                         descripcion="", imagen=""):
        codigo = str(codigo)

        if self.buscar_producto(codigo) is not None:
            raise ValueError(
                f"Ya existe un producto con el codigo {codigo}"
            )

        if float(precio) < 0:
            raise ValueError("El precio no puede ser negativo.")

        if int(stock) < 0:
            raise ValueError("El stock no puede ser negativo.")

        producto = Producto(
            codigo,
            nombre,
            categoria,
            precio,
            stock,
            descripcion,
            imagen
        )

        self.productos.append(producto)
        self.guardar_datos()
        return producto

    def mostrar_inventario(self):
        return self.productos

    def buscar_producto(self, codigo):
        codigo = str(codigo)

        for producto in self.productos:
            if producto.codigo == codigo:
                return producto

        return None

    def entrada_inventario(self, codigo, cantidad):
        producto = self.buscar_producto(codigo)

        if producto is None:
            raise ValueError("Producto no encontrado.")

        cantidad = int(cantidad)

        if cantidad <= 0:
            raise ValueError(
                "La cantidad agregada debe ser mayor a cero."
            )

        producto.actualizar_stock(cantidad)
        self.guardar_datos()
        return producto

    # -------------------------
    # VENTAS
    # -------------------------

    def registrar_venta(self, codigo, cantidad):
        producto = self.buscar_producto(codigo)

        if producto is None:
            raise ValueError("Producto no encontrado.")

        cantidad = int(cantidad)

        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor a cero.")

        if cantidad > producto.stock:
            raise ValueError("Stock insuficiente.")

        producto.stock -= cantidad

        venta = Venta(producto, cantidad)
        self.ventas.append(venta)
        self.guardar_datos()

        return venta

    # -------------------------
    # REPORTES
    # -------------------------

    def reporte_ventas(self):
        total_general = sum(
            venta.total for venta in self.ventas
        )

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
        self.guardar_datos()
        return usuario

    def mostrar_usuarios(self):
        return self.usuarios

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
                try:
                    codigo = input("Codigo: ")
                    nombre = input("Nombre: ")
                    categoria = input("Categoria: ")
                    precio = float(input("Precio: "))
                    stock = int(input("Stock inicial: "))

                    self.agregar_producto(
                        codigo,
                        nombre,
                        categoria,
                        precio,
                        stock
                    )
                    print("Producto agregado correctamente.")
                except ValueError as error:
                    print(error)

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
                try:
                    codigo = input("Codigo del producto: ")
                    cantidad = int(input("Cantidad a vender: "))
                    venta = self.registrar_venta(codigo, cantidad)

                    print("Venta realizada con exito.")
                    venta.mostrar_factura()
                except ValueError as error:
                    print(error)

            elif opcion == "5":
                try:
                    codigo = input("Codigo del producto: ")
                    cantidad = int(input("Cantidad a agregar: "))
                    self.entrada_inventario(codigo, cantidad)

                    print("Inventario actualizado.")
                except ValueError as error:
                    print(error)

            elif opcion == "6":
                ventas, total = self.reporte_ventas()

                if not ventas:
                    print("No existen ventas registradas.")
                else:
                    print("\n===== REPORTE DE VENTAS =====")

                    for venta in ventas:
                        print(
                            f"{venta.fecha} | "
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

                if op == "1":
                    tipo = "administrador"
                elif op == "2":
                    tipo = "cajero"
                else:
                    print("Opcion de usuario invalida.")
                    continue

                try:
                    self.agregar_usuario(tipo, nombre)
                    print("Usuario registrado correctamente.")
                except ValueError as error:
                    print(error)

            elif opcion == "8":
                if not self.usuarios:
                    print("No hay usuarios registrados.")

                for usuario in self.usuarios:
                    usuario.mostrar_info()

            elif opcion == "9":
                self.guardar_datos()
                print("Datos guardados correctamente.")
                print("Gracias por utilizar el sistema.")
                break

            else:
                print("Opcion invalida.")


if __name__ == "__main__":
    ferreteria = Ferreteria()

    # Los productos de ejemplo se agregan solamente cuando
    # la base de datos esta vacia.
    if not ferreteria.productos:
        ferreteria.agregar_producto(
            "001",
            "Martillo",
            "Herramientas",
            150,
            20
        )
        ferreteria.agregar_producto(
            "002",
            "Pintura Blanca",
            "Pinturas",
            350,
            15
        )
        ferreteria.agregar_producto(
            "003",
            "Cemento",
            "Materiales",
            220,
            30
        )

    ferreteria.menu()
