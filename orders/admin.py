from django.contrib import admin
from .models import OrderTransaction, OrderLine

class OrderLineInline(admin.TabularInline):
    model = OrderLine
    extra = 0

@admin.register(OrderTransaction)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_no', 'patient', 'ordered_by', 'order_status', 'ordered_at']
    list_filter = ['order_status']
    inlines = [OrderLineInline]
