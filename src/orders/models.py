from django.db import models
from accounts.models import User
from food_staff.models import FoodItem


STATUS_CHOICES = (
    ('Pending', 'Pending'),
    ('Accepted', 'Accepted'),
    ('Delivered', 'Delivered'),
    ('Cancelled', 'Cancelled'),
)


class Order(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    campus_location = models.CharField(max_length=255)
    time_of_order = models.DateTimeField(auto_now_add=True)
    room = models.CharField(max_length=255, blank=True, null=True)
    department = models.CharField(max_length=255, blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)

    # Financial
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=100)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.__original_status = self.status

    def clean(self):
        from django.core.exceptions import ValidationError
        
        if self.pk:
            old_status = self.__original_status
            new_status = self.status
            
            if old_status == 'Delivered' and new_status in ['Pending', 'Cancelled', 'Accepted']:
                raise ValidationError({'status': "A delivered order cannot be changed back to pending."})
            
            if old_status == 'Cancelled' and new_status in ['Delivered', 'Accepted', 'Pending']:
                raise ValidationError({'status': "A cancelled order cannot be changed to delivered or accepted."})
                
            if old_status == 'Accepted' and new_status in [ 'Pending', 'Cancelled']:
                raise ValidationError({'status': "An accepted order cannot be changed to pending or cancelled."})
                
        super().clean()

    def calculate_subtotal(self):
        return sum(item.subtotal for item in self.orderitem_set.all())

    def calculate_total(self):
        return self.subtotal + self.delivery_fee

    def __str__(self):
        return f"Order #{self.pk} by {self.customer.username} — {self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    fooditem = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}x {self.fooditem.name}"