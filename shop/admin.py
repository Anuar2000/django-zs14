from django.contrib import admin

from .models import Customer, Product, Order, OrderItem, QueryLog

admin.site.register(Customer)
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(OrderItem)


# Барлық сұрақтар мен қателерді admin-нен көру үшін
@admin.register(QueryLog)
class QueryLogAdmin(admin.ModelAdmin):
    list_display = ["created_at", "question", "error"]
