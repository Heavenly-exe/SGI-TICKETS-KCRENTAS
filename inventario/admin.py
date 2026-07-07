from django.contrib import admin
from django import forms
from django.utils import timezone
from .models import Marca, TipoEquipo, Producto, Equipo, Asignacion, MovimientoEquipo, StockItem, MovimientoStock, Cliente, TipoMovimientoStock, EstadoEquipo, CondicionEquipo, TipoMovimientoEquipo

@admin.register(Marca)
class MarcaAdmin(admin.ModelAdmin):
    list_display = ("marca_id", "nombre")
    
    def get_readonly_fields(self, request, obj = None):
        if obj:
            return("nombre",)
        return super().get_readonly_fields(request, obj)
    
    def has_delete_permission(self, request, obj =None):
        return False

    
@admin.register(TipoEquipo)
class TipoEquipoAdmin(admin.ModelAdmin):
    list_display = ("tipo_equipo_id", "nombre")
    def get_readonly_fields(self, request, obj =None):
        if obj:
            return("nombre",)
        return super().get_readonly_fields(request, obj)
    
    def has_delete_permission(self, request, obj = ...):
        return False


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("producto_id","marca", "tipo_equipo", "modelo", "procesador", "ram_base", "disco_base")
    search_fields = ("modelo", "marca__nombre", "tipo_equipo__nombre", "procesador", "ram_base", "disco_base")
    
    def get_readonly_fields(self, request, obj =None):
        if obj:
            return("marca","tipo_equipo","modelo","procesador","generacion_procesador","ram_base","disco_base")
        return super().get_readonly_fields(request, obj)
    
    def has_delete_permission(self, request, obj = ...):
        return False


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ("equipo_id","producto","folio","serial","condicion","estado")
    search_fields = ("folio", "serial", "producto__modelo")
    readonly_fields = ("fecha_ingreso",)
    exclude = ("estado",)
    
    def save_model(self, request, obj, form, change):
        if not change:
            if obj.condicion == CondicionEquipo.NUEVO:
                obj.estado = EstadoEquipo.DISPONIBLE
                
            elif obj.condicion == CondicionEquipo.SEMINUEVO:
                obj.estado = EstadoEquipo.POR_REVISAR
        super().save_model(request, obj, form, change)

    def get_readonly_fields(self, request, obj =None):
        if obj:
            return self.readonly_fields + ("producto","folio","serial","numero_factura","condicion")
        return self.readonly_fields
    
    def has_delete_permission(self, request, obj =None):
        return False
            


@admin.register(Asignacion)
class AsignacionAdmin(admin.ModelAdmin):
    exclude = ("usuario",)
    list_display = ("equipo","nombre_colaborador","area","fecha_asignacion","fecha_devolucion","usuario")
    actions = ["marcar_como_devuelto"]
    def save_model(self,request,obj,form,change):
        if not obj.usuario_id:
            obj.usuario = request.user
        super().save_model(request, obj, form, change)
        
        if not change:
            equipo = obj.equipo
            equipo.estado = EstadoEquipo.ASIGNADO
            equipo.save()
            
    @admin.action(description= "Marcar como devuelto")
    def marcar_como_devuelto(self,request,queryset):
        for asignacion in queryset:
            if not asignacion.fecha_devolucion:
                asignacion.fecha_devolucion = timezone.now()
                asignacion.save()
                
                equipo = asignacion.equipo
                equipo.estado = EstadoEquipo.POR_REVISAR
                equipo.save()
    
    def has_delete_permission(self, request, obj =None):
        return False
        
@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("cliente_id","nombre_cliente")
    
    def has_delete_permission(self, request, obj = None):
        return False

class MovimientoEquipoAdminForm(forms.ModelForm):
    def clean(self):
        cleaned_data = super().clean()
        equipo = cleaned_data.get("equipo")
        tipo_movimiento = cleaned_data.get("tipo_movimiento")
        proveedor_garantia = cleaned_data.get("proveedor_garantia")
        cliente = cleaned_data.get ("cliente")
        
        if equipo and tipo_movimiento:
             if tipo_movimiento in [TipoMovimientoEquipo.SALIDA_RENTA, TipoMovimientoEquipo.SALIDA_VENTA]:
                 if equipo.estado != EstadoEquipo.DISPONIBLE:
                     raise forms.ValidationError ("Este equipo no puede salir por renta o venta porque su estado no es disponible.")
        if tipo_movimiento in [TipoMovimientoEquipo.SALIDA_RENTA, TipoMovimientoEquipo.SALIDA_VENTA]:
            if not cliente:
                raise forms.ValidationError ("Para generar un movimiento de renta o venta es necesario ingresar el cliente")
        
        if tipo_movimiento == TipoMovimientoEquipo.SALIDA_GARANTIA:
            if not proveedor_garantia or not proveedor_garantia.strip():
                raise forms.ValidationError ("Para enviar un equipo a garantía debe indicar el proveedor de garantía.")
            
        if tipo_movimiento == TipoMovimientoEquipo.RETORNO_BODEGA:
            if equipo.estado not in [EstadoEquipo.RENTADO, EstadoEquipo.EN_GARANTIA]:
                raise forms.ValidationError ("Este equipo no puede retornar a bodega porque no está rentado ni en garantía.")
            
        return cleaned_data
    
@admin.register(MovimientoEquipo)
class MovimientoEquipoAdmin(admin.ModelAdmin):
    list_display = ("equipo","cliente","tipo_movimiento")
    exclude = ("usuario",)
    form = MovimientoEquipoAdminForm
    def save_model(self, request, obj, form, change):
        if not obj.usuario_id:
            obj.usuario = request.user
        super().save_model(request, obj, form, change)
        
        if not change:
            equipo = obj.equipo
            
            if obj.tipo_movimiento ==   TipoMovimientoEquipo.SALIDA_RENTA:
                equipo.estado = EstadoEquipo.RENTADO
                
            elif obj.tipo_movimiento == TipoMovimientoEquipo.SALIDA_VENTA:
                equipo.estado = EstadoEquipo.VENDIDO
                equipo.activo = False
                
            elif obj.tipo_movimiento == TipoMovimientoEquipo.SALIDA_GARANTIA:
                equipo.estado = EstadoEquipo.EN_GARANTIA
                
            elif obj.tipo_movimiento == TipoMovimientoEquipo.RETORNO_BODEGA:
                equipo.estado = EstadoEquipo.POR_REVISAR

            equipo.save()

    def get_readonly_fields(self, request, obj = None):
        
        if obj:
            return("equipo","tipo_movimiento", "cliente","proveedor_garantia","fecha")
        return super().get_readonly_fields(request, obj)
    
    def has_delete_permission(self, request, obj = None):
        return False
    
@admin.register(StockItem)
class StockItemAdmin(admin.ModelAdmin):
    list_display = ("categoria","nombre","cantidad_actual")

class MovimientoStockAdminForm(forms.ModelForm):
    def clean(self):
        cleaned_data = super().clean()
        
        stock_item =cleaned_data.get("stock_item")
        tipo_movimiento = cleaned_data.get("tipo_movimiento")
        cantidad = cleaned_data.get("cantidad")
        if stock_item and tipo_movimiento and cantidad:
            if tipo_movimiento == TipoMovimientoStock.SALIDA:
                if cantidad > stock_item.cantidad_actual:
                    raise forms.ValidationError("La acción no se puede ejecutar porque el stock no tiene dicha capacidad.")
        return cleaned_data
            
@admin.register(MovimientoStock)
class MovimientoStockAdmin(admin.ModelAdmin):
    list_display = ("movimiento_stock_id","stock_item","tipo_movimiento","cantidad","equipo_relacionado")
    exclude = ("usuario",)
    form = MovimientoStockAdminForm
    def save_model(self, request, obj, form, change):
        if not obj.usuario_id:
            obj.usuario = request.user
            
        stock_item = obj.stock_item
        
        if not change:
            if obj.tipo_movimiento == TipoMovimientoStock.ENTRADA:
                stock_item.cantidad_actual += obj.cantidad
            elif obj.tipo_movimiento == TipoMovimientoStock.SALIDA:
                stock_item.cantidad_actual -= obj.cantidad
            stock_item.save()
        
        super().save_model(request, obj, form, change)
        
    def get_readonly_fields(self, request, obj =None):
        if obj:
            return(
                "stock_item",
                "ticket",
                "equipo_relacionado",
                "tipo_movimiento",
                "cantidad",
                "fecha",
            )
        return()
    
    def has_delete_permission(self, request, obj =None):
        return False