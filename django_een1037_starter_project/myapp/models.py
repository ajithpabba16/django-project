from django.db import models
from django.contrib.auth.models import User


# --- Existing model kept from starter project ---

class BlogPost(models.Model):
    """A blog post for the coffee shop news/updates section."""
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.FileField(upload_to='myapp_upload/', null=True, blank=True)
    created = models.DateTimeField()
    last_edited = models.DateTimeField()

    def __str__(self):
        return self.title


# --- New models for the coffee shop application ---

class Category(models.Model):
    """A menu category (e.g. Hot Drinks, Cold Drinks, Pastries).
    MenuItems belong to a category via ForeignKey."""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'


class MenuItem(models.Model):
    """A single item on the coffee shop menu.
    Each item belongs to one Category (ForeignKey relation)."""
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='items'
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    available = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.name} (£{self.price})'


class Order(models.Model):
    """A customer order. Linked to a User via ForeignKey.
    Contains one or more OrderItems."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('ready', 'Ready for Pickup'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    # Each order is tied to the user who placed it
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders'
    )
    created = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)

    def __str__(self):
        return f'Order #{self.id} by {self.user.username} [{self.status}]'

    def total_price(self):
        """Calculate total price across all line items."""
        return sum(item.subtotal() for item in self.items.all())


class OrderItem(models.Model):
    """A single line item within an Order.
    Has ForeignKey to both Order and MenuItem."""
    # Links to the parent order
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    # Links to the menu item being ordered
    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.menu_item.price * self.quantity

    def __str__(self):
        return f'{self.quantity}x {self.menu_item.name}'


class UserProfile(models.Model):
    """Extended user profile with additional fields for the coffee shop.
    One-to-one relation with Django's built-in User model."""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return f'Profile of {self.user.username}'
