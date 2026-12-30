import re
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase, Client
from django.urls import reverse

from cafe.models import (
    Category,
    MenuItem,
    Offer,
    Order,
    Review,
    ContactMessage,
    NewsletterSubscriber,
)


class HearthAndCrumbTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_cafe', verbosity=0)
        cls.user = User.objects.create_user(
            username='baker_guest',
            email='baker@example.com',
            password='Password123!',
        )
        cls.other_user = User.objects.create_user(
            username='other_guest',
            email='other@example.com',
            password='Password123!',
        )

    def test_public_pages_render_ok(self):
        client = Client()
        for name in ['home', 'menu', 'about', 'contact', 'location', 'help', 'reviews', 'cart', 'login', 'register']:
            resp = client.get(reverse(name))
            self.assertEqual(resp.status_code, 200, f'Page {name} failed with {resp.status_code}')

    def test_existing_auth_flow_preserved(self):
        client = Client()
        # Unauthenticated dashboard redirects to login
        resp = client.get(reverse('dashboard'))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('dashboard')}")

        # Register new user
        resp = client.post(reverse('register'), {
            'username': 'newcafeuser',
            'email': 'newcafe@example.com',
            'password': 'StrongPassword1',
            'confirm_password': 'StrongPassword1',
        }, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(User.objects.filter(username='newcafeuser').exists())

        # Login redirects to dashboard
        resp = client.post(reverse('login'), {
            'username': 'newcafeuser',
            'password': 'StrongPassword1',
        })
        self.assertRedirects(resp, reverse('dashboard'))

        # Logout redirects to login
        resp = client.get(reverse('logout'))
        self.assertRedirects(resp, reverse('login'))

    def test_seeded_menu_structure_and_unique_images(self):
        self.assertEqual(MenuItem.objects.filter(is_home_exclusive=True).count(), 4)
        self.assertEqual(MenuItem.objects.filter(is_home_exclusive=False).count(), 24)
        self.assertEqual(
            Category.objects.filter(items__is_home_exclusive=False).distinct().count(),
            8,
        )

        # Zero duplicate image paths across all menu items & offers with images
        item_imgs = list(MenuItem.objects.values_list('image', flat=True))
        offer_imgs = [img for img in Offer.objects.values_list('image', flat=True) if img]
        static_page_imgs = [
            'cafe/images/hero_coffee_cookies.jpg',
            'cafe/images/about_cafe_interior.jpg',
            'cafe/images/about_roasting.jpg',
            'cafe/images/service_catering.jpg',
            'cafe/images/contact_coffee_bar.jpg',
            'cafe/images/location_storefront.jpg',
            'cafe/images/help_cozy_corner.jpg',
        ]
        all_imgs = item_imgs + offer_imgs + static_page_imgs
        self.assertEqual(len(all_imgs), len(set(all_imgs)), 'Duplicate image path detected!')

    def test_menu_filtering_search_and_sort(self):
        client = Client()
        resp = client.get(reverse('menu') + '?category=cookies')
        self.assertContains(resp, 'Brown Butter Sea Salt Cookie')
        self.assertNotContains(resp, 'Caramel Velvet Latte')

        resp = client.get(reverse('menu') + '?q=Tiramisu')
        self.assertContains(resp, 'Artisan Espresso Tiramisu')

        resp = client.get(reverse('menu') + '?sort=price_asc')
        items = list(resp.context['items'])
        prices = [i.price for i in items]
        self.assertEqual(prices, sorted(prices))

    def test_cart_promo_checkout_and_order_history(self):
        client = Client()
        latte = MenuItem.objects.get(slug='caramel-velvet-latte')
        cake = MenuItem.objects.get(slug='burnt-basque-cheesecake')

        # AJAX add latte
        resp = client.post(
            reverse('cart_add', args=[latte.id]),
            {'quantity': 2},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['cart_count'], 2)

        # Add cake -> subtotal 2*240 + 340 = 820
        client.post(reverse('cart_add', args=[cake.id]), {'quantity': 1})

        # Invalid promo rejected
        resp = client.post(reverse('cart_promo'), {'promo_code': 'NOPE'}, follow=True)
        self.assertContains(resp, 'not a valid promo code')

        # Valid HEARTH20 (20% off ₹820 = ₹164)
        client.post(reverse('cart_promo'), {'promo_code': 'HEARTH20'})
        cart_resp = client.get(reverse('cart'))
        summary = cart_resp.context['summary']
        self.assertEqual(summary['subtotal'], Decimal('820.00'))
        self.assertEqual(summary['discount_amount'], Decimal('164.00'))
        self.assertEqual(summary['delivery_fee'], Decimal('0.00'))  # Free over 600

        # Checkout requires login
        resp = client.get(reverse('checkout'))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('checkout')}")

        # Log in and place order
        client.force_login(self.user)
        resp = client.post(reverse('checkout'), {
            'customer_name': 'Baker Guest',
            'email': 'baker@example.com',
            'phone': '9876543210',
            'fulfillment_type': 'delivery',
            'address': '12th Main Road',
            'city': 'Bengaluru',
            'pincode': '560038',
            'payment_method': 'upi',
            'notes': 'Oat milk latte please',
        })
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertRedirects(resp, reverse('order_detail', args=[order.order_number]))
        self.assertEqual(order.promo_code, 'HEARTH20')
        self.assertEqual(order.items.count(), 2)
        self.assertEqual(client.session.get('cart'), {})

        # Other user cannot access order receipt
        other_client = Client()
        other_client.force_login(self.other_user)
        self.assertEqual(
            other_client.get(reverse('order_detail', args=[order.order_number])).status_code,
            404,
        )

        # Reorder restores items to cart
        resp = client.post(reverse('reorder', args=[order.order_number]))
        self.assertRedirects(resp, reverse('cart'))
        self.assertEqual(sum(client.session['cart'].values()), 3)

    def test_contact_review_and_newsletter(self):
        client = Client()
        client.post(reverse('contact'), {
            'name': 'Maya',
            'email': 'maya@example.com',
            'phone': '9999999999',
            'subject': 'Catering & Events',
            'message': 'Coffee bar for 60 guests.',
        })
        self.assertEqual(ContactMessage.objects.count(), 1)

        client.post(reverse('reviews'), {
            'customer_name': 'Arjun',
            'rating': '5',
            'title': 'Cozy morning spot',
            'comment': 'Loved the cardamom knot and pour-over.',
            'favorite_item': 'Swedish Cardamom Knot',
        })
        self.assertTrue(Review.objects.filter(customer_name='Arjun', rating=5).exists())

        client.post(reverse('newsletter'), {'email': 'reader@example.com'})
        self.assertTrue(NewsletterSubscriber.objects.filter(email='reader@example.com').exists())
