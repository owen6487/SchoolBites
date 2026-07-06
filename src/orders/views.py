from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Order, OrderItem
from food_staff.models import FoodItem




@login_required
def order_food(request, food_id):
    """Single-item order: show form (GET) or create order (POST)."""
    fooditem = get_object_or_404(FoodItem, id=food_id, status='Available')

    if request.method == 'POST':
        campus_location = request.POST.get('campus_location', '').strip()
        room = request.POST.get('room', '').strip()
        department = request.POST.get('department', '').strip()

        # Quantity: clamp between 1 and available stock
        try:
            qty = max(1, min(int(request.POST.get('quantity', 1)), fooditem.stock))
        except ValueError:
            qty = 1

        # Validation
        if not campus_location:
            messages.error(request, "Campus location is required.")
            return render(request, 'orders/order_food.html', {
                'fooditem': fooditem,
                'total_estimate': fooditem.price + 100,
            })

        if not room:
            messages.error(request, "Room / Office number is required.")
            return render(request, 'orders/order_food.html', {
                'fooditem': fooditem,
                'total_estimate': fooditem.price + 100,
            })

        # Create the order
        order = Order.objects.create(
            customer=request.user,
            campus_location=campus_location,
            room=room,
            department=department,
        )

        OrderItem.objects.create(
            order=order,
            fooditem=fooditem,
            quantity=qty,
            price=fooditem.price,
            subtotal=fooditem.price * qty,
        )

        # Recalculate order totals and deduct stock
        order.subtotal = order.calculate_subtotal()
        order.total = order.calculate_total()
        order.save()
        fooditem.stock -= qty
        fooditem.save()

        messages.success(request, f"Order #{order.pk} placed successfully!")
        return redirect('my_orders')

    # GET: Show order form
    return render(request, 'orders/order_food.html', {
        'fooditem': fooditem,
        'total_estimate': fooditem.price + 100,
    })



@login_required
def my_orders(request):
    """Customer views all their own orders."""
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'orders/my_orders.html', {'orders': orders})
