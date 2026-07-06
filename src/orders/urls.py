from django.urls import path
from . import views

urlpatterns = [
    # Customer
    path('order/<int:food_id>/',      views.order_food,          name='order_food'),
    path('orders/my/',                views.my_orders,           name='my_orders'),

   
]
