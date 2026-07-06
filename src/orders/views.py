from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Order, OrderItem
from food_staff.models import FoodItem




@login_required
def order_food(request, food_id):
    fooditem = get_object_or_404(FoodItem, id=food_id, status='Available')

    if request.method == 'POST':
        campus_location = request.POST.get('campus_location', '').strip()
        room = request.POST.get('room', '').strip()
        department = request.POST.get('department', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()

        try:
            qty = max(1, min(int(request.POST.get('quantity', 1)), fooditem.stock))
        except (ValueError, TypeError):
            qty = 1

        total_estimate = (fooditem.price * qty) + 100

        if not campus_location:
            messages.error(request, "Campus location is required.")
            return render(request, 'orders/order_food.html', {
                'fooditem': fooditem,
                'total_estimate': total_estimate,
                'qty': qty,
            })

        if not room:
            messages.error(request, "Room / Office number is required.")
            return render(request, 'orders/order_food.html', {
                'fooditem': fooditem,
                'total_estimate': total_estimate,
                'qty': qty,
            })
        if not phone_number:    
            messages.error(request, "Phone number is required.")
            return render(request, 'orders/order_food.html', {
                'fooditem': fooditem,
                'total_estimate': total_estimate,
                'qty': qty,
            })    

        order = Order.objects.create(
            customer=request.user,
            campus_location=campus_location,
            room=room,
            department=department,
            phone_number=phone_number,
        )

        OrderItem.objects.create(
            order=order,
            fooditem=fooditem,
            quantity=qty,
            price=fooditem.price,
            subtotal=fooditem.price * qty,
        )

        order.subtotal = order.calculate_subtotal()
        order.total = order.calculate_total()
        order.save()
        fooditem.stock -= qty
        fooditem.save()

        messages.success(request, f"Order #{order.pk} placed successfully!")
        return redirect('my_orders')

    return render(request, 'orders/order_food.html', {
        'fooditem': fooditem,
        'total_estimate': fooditem.price + 100,
        'qty': 1,
    })


@login_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'orders/my_orders.html', {'orders': orders})
