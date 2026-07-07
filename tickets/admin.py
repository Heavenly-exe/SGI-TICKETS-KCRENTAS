from django.contrib import admin
from django.utils import timezone
from .models import Ticket, AccionTicket, EstadoTicket, ProductoSolicitado, EquipoRelacionado
from django import forms
from django.forms.models import BaseInlineFormSet

class ProductoSolicitadoInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()

        tipo_ticket = self.instance.tipo_ticket

        requiere_productos = tipo_ticket in [
            "renta",
            "venta",
        ]

        if requiere_productos:
            tiene_productos = False

            for form in self.forms:
                if form.cleaned_data and not form.cleaned_data.get("DELETE", False):
                    producto = form.cleaned_data.get("producto")

                    if producto:
                        tiene_productos = True

            if not tiene_productos:
                raise forms.ValidationError(
                    "Los tickets de renta o venta deben tener al menos un producto solicitado."
                )

class EquipoRelacionadoInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()

        tipo_ticket = self.instance.tipo_ticket

        requiere_equipos = tipo_ticket in [
            "soporte_tecnico",
            "habilitacion_equipo",
            "garantia_proveedor",
            "mantenimiento_repotenciacion",
            "cambio_fisico",
        ]

        if requiere_equipos:
            tiene_equipos = False

            for form in self.forms:
                if form.cleaned_data and not form.cleaned_data.get("DELETE", False):
                    equipo = form.cleaned_data.get("equipo")

                    if equipo:
                        tiene_equipos = True

            if not tiene_equipos:
                raise forms.ValidationError(
                    "Este tipo de ticket debe tener al menos un equipo relacionado."
                )
                

class ProductoSolicitadoInline(admin.TabularInline):
    model = ProductoSolicitado
    formset = ProductoSolicitadoInlineFormSet
    autocomplete_fields = ("producto",)
    extra = 1
    
class EquipoRelacionadoInline(admin.TabularInline):
    model = EquipoRelacionado
    formset = EquipoRelacionadoInlineFormSet
    autocomplete_fields = ("equipo",)
    extra = 1
    
    
@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    exclude = ("usuario",)
    readonly_fields = ("estado","fecha_creacion","fecha_finalizacion")
    list_display = ("ticket_id", "tipo_ticket","cliente","prioridad","estado")
    inlines = [ProductoSolicitadoInline, EquipoRelacionadoInline]
    def save_model(self, request, obj, form, change):
        if not obj.usuario_id:
            obj.usuario = request.user
        super().save_model(request, obj, form, change)
        
    def get_readonly_fields(self, request, obj =None):
        if obj:
            return self.readonly_fields + ("tipo_ticket","prioridad")
        return self.readonly_fields
    
    def has_delete_permission(self, request, obj = None):
        return False
        
class AccionTicketAdminForm(forms.ModelForm):
    def clean(self):
        cleaned_data = super().clean()

        estado_resultante = cleaned_data.get("estado_resultante")
        estado_equipo_resultante = cleaned_data.get("estado_equipo_resultante")
        ticket = cleaned_data.get("ticket")

        if estado_resultante == EstadoTicket.FINALIZADO:
            if ticket and ticket.equipos_relacionados.exists() and not estado_equipo_resultante:
                raise forms.ValidationError(
                "Para cerrar el ticket debe indicar el estado final del equipo."
                )

        return cleaned_data

@admin.register(AccionTicket)           
class AccionTicketAdmin(admin.ModelAdmin):
    exclude = ("usuario",)
    list_display = ("accion_ticket_id","ticket", "descripcion","estado_resultante","estado_equipo_resultante")
    form = AccionTicketAdminForm
    def save_model(self, request, obj, form, change):
        if not obj.usuario_id:
            obj.usuario = request.user
        super().save_model(request, obj, form, change)
        if not change:
            ticket = obj.ticket
            if obj.estado_resultante:
                ticket.estado = obj.estado_resultante
            
                if obj.estado_resultante == EstadoTicket.FINALIZADO:
                    ticket.fecha_finalizacion = timezone.now()
                ticket.save()
        
            if obj.estado_equipo_resultante:
                for equipo_relacionado in ticket.equipos_relacionados.all():
                    equipo = equipo_relacionado.equipo
                    equipo.estado = obj.estado_equipo_resultante
                    equipo.save()
            
    def get_readonly_fields(self, request, obj = None):
        if obj:
            return("ticket","estado_resultante","estado_equipo_resultante","fecha_accion","descripcion")
        return super().get_readonly_fields(request, obj)

    def has_delete_permission(self, request, obj =None):
        return False
        
