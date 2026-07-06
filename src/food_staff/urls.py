from django.urls import path
from . import views

urlpatterns = [
    path('staff/menu/',                       views.food_list,        name='food_list'),
    path('staff/menu/add/',                   views.add_food_item,    name='add_food_item'),
    path('staff/menu/<int:id>/update/',       views.update_food_item, name='update_food_item'),
    path('staff/menu/<int:id>/delete/',       views.delete_food_item, name='delete_food_item'),
    path('staff/menu/<int:id>/',              views.view_food_item,   name='view_food_item'),
]
