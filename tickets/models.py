from django.db import models
from django.conf import settings
from inventario.models import EstadoEquipo


class TipoTicket(models.TextChoices):
    RENTA = "renta", "Renta"
    VENTA = "venta", "Venta"
    SOPORTE_TECNICO = "soporte_tecnico", "Soporte técnico"
    HABILITACION_EQUIPO = "habilitacion_equipo", "Habilitación de equipo"
    GARANTIA_PROVEEDOR = "garantia_proveedor", "Garantía proveedor"
    MANTENIMIENTO_REPOTENCIACION = "mantenimiento_repotenciacion", "Mantenimiento / repotenciación"
    CAMBIO_FISICO = "cambio_fisico", "Cambio físico"

    
class PrioridadTicket (models.TextChoices):
    BAJA = "baja", "Baja"
    MEDIA = "media", "Media"
    ALTA = "alta", "Alta"


class EstadoTicket (models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    ASIGNADO = "asignado", "Asignado"
    EN_PROCESO = "en_proceso", "En proceso"
    EN_ESPERA = "en_espera", "En espera"
    VALIDACION = "validacion", "Validación"
    FINALIZADO = "finalizado", "Finalizado"
    RECHAZADO = "rechazado", "Rechazado"
 
    
class Ticket(models.Model):
    ticket_id = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    tipo_ticket = models.CharField(max_length=100, choices=TipoTicket.choices)
    cliente = models.ForeignKey("inventario.Cliente", on_delete=models.PROTECT, blank=True, null=True)
    prioridad = models.CharField(max_length=100, choices=PrioridadTicket.choices)
    estado = models.CharField(max_length=100, choices=EstadoTicket.choices, default=EstadoTicket.PENDIENTE)
    descripcion = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_finalizacion = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.get_tipo_ticket_display()} -- {self.get_prioridad_display()} -- {self.get_estado_display()}"


class AccionTicket(models.Model):
    accion_ticket_id = models.BigAutoField(primary_key=True)
    ticket = models.ForeignKey(Ticket, on_delete=models.PROTECT)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    estado_resultante = models.CharField(max_length=100, choices=EstadoTicket.choices, blank=True, default="")
    estado_equipo_resultante = models.CharField(max_length=100, choices=EstadoEquipo.choices, blank=True, default="")
    fecha_accion = models.DateTimeField(auto_now_add=True)
    descripcion = models.TextField()

    def __str__(self):
        return f"{self.ticket} -- {self.descripcion}"


class ProductoSolicitado(models.Model):
    producto_solicitado_id = models.BigAutoField(primary_key=True)
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.PROTECT,
        related_name="productos_solicitados"
    )
    producto = models.ForeignKey("inventario.Producto", on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = "Producto solicitado"
        verbose_name_plural = "Productos solicitados"

    def __str__(self):
        return f"{self.producto} -- ({self.cantidad})"
    
class EquipoRelacionado (models.Model):
    equipo_relacionado_id = models.BigAutoField(primary_key=True)
    ticket = models.ForeignKey(Ticket, on_delete=models.PROTECT, related_name="equipos_relacionados")
    equipo = models.ForeignKey("inventario.Equipo", on_delete=models.PROTECT)
    
    class Meta:
        verbose_name = "Equipo relacioado"
        verbose_name_plural = "Equipo relacionado"
        unique_together = ("ticket", "equipo")
        
        def __str__(self):
            return f"{"self.ticket"} -- {self.equipo}"