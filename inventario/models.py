from django.db import models
from django.conf import settings

class Marca(models.Model):
    marca_id = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length= 100, unique=True)
    
    class Meta:
        verbose_name = "Marca"
        verbose_name_plural = "Marcas"
    
    def __str__(self):
        return self.nombre 
    
    
class TipoEquipo (models.Model):
    tipo_equipo_id = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length= 100, unique=True)
    
    class Meta:
        verbose_name = "Tipo de equipo"
        verbose_name_plural = "Tipo de equipo"
    
    def __str__(self):
        return self.nombre
    

class Producto(models.Model):
    producto_id = models.BigAutoField(primary_key=True)
    marca = models.ForeignKey(Marca , on_delete=models.PROTECT)
    tipo_equipo = models.ForeignKey(TipoEquipo, on_delete=models.PROTECT)
    modelo = models.CharField(max_length=100)
    procesador = models.CharField(max_length= 50, blank= True)
    generacion_procesador = models.CharField(max_length=50, blank=True)
    ram_base = models.CharField(max_length=50 , blank= True)
    disco_base = models.CharField(max_length=50, blank= True)
    
    
    def __str__(self):
        partes = [str(self.marca),
                  str(self.tipo_equipo),
                  self.modelo,
                  self.procesador,
                  self.generacion_procesador,
                  self.ram_base,
                  self.disco_base,
                  ]
        partes_registradas = [parte for parte in partes if parte]
        return " ".join(partes_registradas)
        
    
class CondicionEquipo(models.TextChoices):
    NUEVO = "nuevo","Nuevo"
    SEMINUEVO = "seminuevo", "Seminuevo"
    
class EstadoEquipo (models.TextChoices):
    DISPONIBLE = "disponible", "Disponible"
    POR_REVISAR = "por_revisar", "Por revisar"
    EN_REVISION = "en_revision", "En revisión"
    EN_REPARACION = "en_reparacion", "En reparación"
    ASIGNADO = "asignado", "Asignado"
    EN_GARANTIA = "en_garantia", "En garantía"
    PARA_REPUESTOS = "para_repuestos", "Para repuestos"
    RENTADO = "rentado", "Rentado"
    VENDIDO = "vendido", "Vendido"
    
class Equipo(models.Model):
    equipo_id = models.BigAutoField(primary_key=True)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    folio = models.CharField(max_length=50, unique=True)
    serial = models.CharField(max_length=100, blank=True)
    numero_factura = models.CharField(max_length=50, blank=True)
    condicion = models.CharField(max_length=20,choices=CondicionEquipo.choices)
    estado = models.CharField(max_length=30,choices=EstadoEquipo.choices)
    observaciones = models.TextField(blank=True)
    fecha_ingreso = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    
    def save(self, *args, **kwargs):
        if self.folio:
            self.folio = self.folio.strip().upper()
        super().save(*args,**kwargs)
    
    def __str__(self):
        return f"{self.folio} - {self.producto}"
    
class Asignacion(models.Model):
    asignacion_id = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    equipo = models.ForeignKey(Equipo, on_delete=models.PROTECT)
    fecha_asignacion = models.DateTimeField(auto_now_add=True)
    nombre_colaborador = models.CharField(max_length=100)
    area = models.CharField(max_length=50)
    fecha_devolucion = models.DateTimeField(blank=True, null=True)
    observaciones = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Asignacion"
        verbose_name_plural = "Asignaciones"
    
    def __str__(self):
        return f"{self.nombre_colaborador} --> {self.equipo}"
    
class Cliente (models.Model):
    cliente_id = models.BigAutoField(primary_key=True)
    nombre_cliente = models.CharField(max_length=200, unique=True)
    def __str__(self):
         return self.nombre_cliente
    
    
class TipoMovimientoEquipo(models.TextChoices):
    ENTRADA = "entrada", "Entrada"
    SALIDA_RENTA = "salida_renta", "Salida por renta"
    SALIDA_VENTA = "salida_venta", "Salida por venta"
    SALIDA_GARANTIA = "salida_garantia", "Salida por garantía"
    RETORNO_BODEGA = "retorno_bodega", "Retorno a bodega"
    
class MovimientoEquipo (models.Model):
    movimiento_equipo_id = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    equipo = models.ForeignKey(Equipo, on_delete=models.PROTECT)
    tipo_movimiento = models.CharField(max_length=50, choices=TipoMovimientoEquipo.choices)
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True)
    proveedor_garantia = models.CharField(max_length=100,blank=True)
    numero_caso_garantia = models.CharField(max_length=100,blank=True)
    descripcion = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Movimiento de equipo"
        verbose_name_plural = "Movimiento de equipos"
        
    def __str__(self):
        return f"{self.equipo} --> Cliente ({self.cliente}) --> {self.get_tipo_movimiento_display()}"
    
class CategoriaStock (models.TextChoices):
    RAM = "ram" , "Memoria RAM"
    DISCO = "disco" , "Disco"
    PERIFERICO = "periferico", "Periférico"
    ACCESORIO = "accesorio", "Accesorio"
    OTRO = "otro", "Otro"
    
class StockItem(models.Model):
    stock_item_id = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    categoria = models.CharField(max_length=40,choices=CategoriaStock.choices)
    cantidad_actual = models.PositiveIntegerField(default=0)
    observaciones = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.get_categoria_display()} - {self.nombre} ({self.cantidad_actual})"

class TipoMovimientoStock(models.TextChoices):
    ENTRADA = "entrada", "Entrada"
    SALIDA = "salida", "Salida"
    
class MovimientoStock(models.Model):
    stock_item = models.ForeignKey(StockItem, on_delete=models.PROTECT)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    movimiento_stock_id = models.BigAutoField(primary_key=True)
    ticket = models.ForeignKey("tickets.Ticket",on_delete=models.PROTECT, blank=True,null=True)
    equipo_relacionado = models.ForeignKey(Equipo, on_delete=models.PROTECT, blank=True, null=True )
    tipo_movimiento = models.CharField(max_length=50, choices=TipoMovimientoStock.choices)
    cantidad = models.PositiveIntegerField()
    fecha = models.DateTimeField(auto_now_add=True)
    descripcion = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Movimiento de stock"
        verbose_name_plural = "Movimiento de stock"
    
    def __str__(self):
        return f"{self.stock_item} --> {self.get_tipo_movimiento_display()} ({self.cantidad})"
    

