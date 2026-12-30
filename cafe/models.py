from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)
    description = models.CharField(max_length=220, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=130, unique=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.CharField(
        max_length=200,
        help_text='Static path relative to static/, e.g. cafe/images/menu_velvet_latte.png',
    )
    badge = models.CharField(max_length=40, blank=True)
    is_featured = models.BooleanField(default=False)
    is_home_exclusive = models.BooleanField(
        default=False,
        help_text='Shown in Home Featured section with unique photography without duplicating Menu cards.',
    )
    is_available = models.BooleanField(default=True)
    is_veg = models.BooleanField(default=True)
    prep_time_mins = models.PositiveIntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category__display_order', 'name']

    def __str__(self):
        return f"{self.name} (₹{self.price})"


class Offer(models.Model):
    title = models.CharField(max_length=120)
    code = models.CharField(max_length=32, unique=True)
    discount_percent = models.PositiveIntegerField(default=10)
    min_order = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    description = models.TextField()
    badge_label = models.CharField(max_length=50, default='Limited Offer')
    image = models.CharField(max_length=200, blank=True)
    valid_until = models.CharField(max_length=60, default='Valid all season')
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'title']

    def __str__(self):
        return f"{self.title} ({self.code})"


class Order(models.Model):
    FULFILLMENT_CHOICES = [
        ('delivery', 'Home Delivery'),
        ('pickup', 'Café Counter Pickup'),
        ('dine_in', 'Dine-In Table Ready'),
    ]
    PAYMENT_CHOICES = [
        ('upi', 'UPI / QR at Checkout'),
        ('card', 'Credit / Debit Card'),
        ('cod', 'Pay on Delivery / Counter'),
    ]
    STATUS_CHOICES = [
        ('placed', 'Order Placed'),
        ('preparing', 'Freshly Preparing'),
        ('ready', 'Ready / Out for Delivery'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    order_number = models.CharField(max_length=32, unique=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='cafe_orders')
    customer_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    fulfillment_type = models.CharField(max_length=20, choices=FULFILLMENT_CHOICES, default='delivery')
    address = models.TextField(blank=True)
    city = models.CharField(max_length=80, blank=True)
    pincode = models.CharField(max_length=12, blank=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='cod')
    promo_code = models.CharField(max_length=32, blank=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='placed')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order_number} — {self.customer_name} (₹{self.total_amount})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.SET_NULL, null=True, blank=True)
    item_name = models.CharField(max_length=120)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}x {self.item_name}"


class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='cafe_reviews')
    customer_name = models.CharField(max_length=100)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5,
    )
    title = models.CharField(max_length=120)
    comment = models.TextField()
    favorite_item = models.CharField(max_length=120, blank=True)
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.customer_name} — {self.rating}★"


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=140)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject} — {self.name}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
