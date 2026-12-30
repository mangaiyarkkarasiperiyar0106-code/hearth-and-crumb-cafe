from django.contrib import admin
from .models import (
    Category,
    MenuItem,
    Offer,
    Order,
    OrderItem,
    Review,
    ContactMessage,
    NewsletterSubscriber,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'display_order')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_featured', 'is_home_exclusive', 'is_available')
    list_filter = ('category', 'is_featured', 'is_home_exclusive', 'is_available', 'is_veg')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('title', 'code', 'discount_percent', 'min_order', 'is_active')
    list_filter = ('is_active',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('item_name', 'unit_price', 'quantity', 'line_total')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer_name', 'fulfillment_type', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'fulfillment_type', 'payment_method')
    search_fields = ('order_number', 'customer_name', 'email', 'phone')
    inlines = [OrderItemInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'rating', 'title', 'favorite_item', 'is_approved', 'created_at')
    list_filter = ('rating', 'is_approved')


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'created_at')
    search_fields = ('name', 'email', 'subject')


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'created_at')
