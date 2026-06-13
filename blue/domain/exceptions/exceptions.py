class StockInsuficiente(Exception):
    """Se lanza cuando no hay suficiente stock para completar la orden."""
    pass

class ProductoNoEncontrado(Exception):
    """Se lanza cuando el producto no existe."""
    pass

class OrdenNoEncontrada(Exception):
    """Se lanza cuando la orden no existe."""
    pass

class UsuarioNoEncontrado(Exception):
    """Se lanza cuando el usuario no existe."""
    pass

class UsuarioDuplicado(Exception):
    """Se lanza cuando el usuario ya existe"""

class OrdenDuplicado(Exception):
    """Se lanza cuando la orden ya existe"""