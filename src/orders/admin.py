from django.contrib import admin
from .models import Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
  
    list_display = ('id', 'customer', 'get_customer_username', 'get_customer_email', 'phone_number', 'campus_location', 'get_food_items', 'status', 'total', 'time_of_order', 'room', 'department')
    list_editable = ('status',)

    ordering = ('customer',)
    list_filter = ('status', 'time_of_order')
    search_fields = ('customer__username', 'customer__first_name', 'customer__last_name', 'campus_location', 'phone_number', 'room', 'department','customer__email')
    inlines = [OrderItemInline]

    def get_customer_username(self, obj):
        return obj.customer.username
    get_customer_username.short_description = 'Username'

    def get_customer_email(self, obj):
        return obj.customer.email
    get_customer_email.short_description = 'Email'

    def get_food_items(self, obj):
        return ", ".join([f"{item.quantity}x {item.fooditem.name}" for item in obj.orderitem_set.all()])
    get_food_items.short_description = 'Food Items'

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'get_customer_email', 'get_phone_number', 'fooditem', 'quantity', 'subtotal')

    def get_customer_email(self, obj):
        return obj.order.customer.email
    get_customer_email.short_description = 'Customer Email'

    def get_phone_number(self, obj):
        return obj.order.phone_number
    get_phone_number.short_description = 'Phone Number'
