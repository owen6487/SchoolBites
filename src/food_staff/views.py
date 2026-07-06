from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import FoodItem
from .forms import FoodItemForm



@login_required

def food_list(request):
    if not _staff_or_admin(request):
        messages.error(request, "You are not authorized to access this page.")
        return redirect("home")
    fooditems = FoodItem.objects.all()
    return render(request, 'food_staff/food_list.html', {'fooditems': fooditems})





def _staff_or_admin(request):
    return request.user.role in ("STAFF", "ADMIN")


@login_required
def add_food_item(request):
    if not _staff_or_admin(request):
        messages.error(request, "You are not authorized to access this page.")
        return redirect("home")
    if request.method == 'POST':
        form = FoodItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Food item added successfully.")
            return redirect('food_list')
    else:
        form = FoodItemForm()
    return render(request, 'food_staff/add_food_item.html', {'form': form})


@login_required
def update_food_item(request, id):
    if not _staff_or_admin(request):
        messages.error(request, "You are not authorized to access this page.")
        return redirect("home")
    fooditem = get_object_or_404(FoodItem, id=id)
    if request.method == 'POST':
        form = FoodItemForm(request.POST, request.FILES, instance=fooditem)
        if form.is_valid():
            form.save()
            messages.success(request, "Food item updated.")
            return redirect('food_list')
    else:
        form = FoodItemForm(instance=fooditem)
    return render(request, 'food_staff/update_food_item.html', {'form': form, 'fooditem': fooditem})



@login_required
def delete_food_item(request, id):
    if not _staff_or_admin(request):
        messages.error(request, "You are not authorized to access this page.")
        return redirect("home")
    fooditem = get_object_or_404(FoodItem, id=id)
    fooditem.delete()
    messages.success(request, "Food item deleted.")
    return redirect('food_list')


@login_required
def view_food_item(request, id):
    fooditem = get_object_or_404(FoodItem, id=id)
    return render(request, 'food_staff/view_food_item.html', {'fooditem': fooditem})
