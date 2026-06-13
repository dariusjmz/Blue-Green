from app.domain.ports.faq_port import FAQPort
from app.domain.ports.producto_repository import ProductoRepository
from app.domain.ports.orden_repository import OrdenRepository
from app.domain.ports.detalle_orden_repository import DetalleOrdenRepository

class FAQMemoryRepository(FAQPort):
    def __init__(self, producto_repository: ProductoRepository, orden_repository: OrdenRepository, detalle_orden_repository: DetalleOrdenRepository):
        self.producto_repository = producto_repository
        self.orden_repository = orden_repository
        self.detalle_orden_repository = detalle_orden_repository

    FAQS = {
        "hola": "Hola, soy tu asistente virtual de Kegovc-Mart, dime, ¿cómo puedo ayudarte hoy?",
        "horario": "Nuestro horario en tienda es de Lunes a Viernes de 7AM a 7PM, y los Sabados de 8AM a 6PM. Los Domingos cerramos. Pero yo estoy disponible en cualquier momento que me necesites.",
        "metodos de pago": "En Kegovc-Mart aceptamos efectivo, tarjetas de crédito o débito, PayPal, ApplePay, transferencia directa al dueño y otros... 😈",
        "easter egg 020308 autenticacion verificada hesoyam ultra secreto": "Dios sálvanos del Kegovcalipsis, esto no es un simulacro 🙏",
        "ayuda": "Lista de comandos:- hola - horario - metodos de pago - tiempo de envio - productos",
        "chinga tu madre": "La tuya we qpd",
        "tiempo de envio": "En Kegovc-Mart sabemos que su tiempo es muy valioso y por eso nuestros envíos a la ZMG toman entre 1 y 2 días habiles, para más dudas, llame al +52 (33)3321-6969",
    }

    def get_answer(self, question: str) -> str | None:

        question = question.lower()
        if question == 'productos':
            productos = self.producto_repository.get_all()
            lista_productos = "Lista de productos:\n"
            for producto in productos:
                lista_productos += f"- {producto.nombre}: ${producto.precio} Stock: {producto.stock}\n"
            return lista_productos

        for key, value in self.FAQS.items():
            if key in question:
                return value

        return "Lista de comandos: - hola - horario - metodos de pago - tiempo de envio - productos - ayuda"