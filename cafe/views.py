import uuid
from decimal import Decimal, ROUND_HALF_UP

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Avg
from django.views.decorators.http import require_POST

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
from .site_config import (
    CAFE_INFO,
    PROMO_CODES,
    DELIVERY_FEE,
    FREE_DELIVERY_THRESHOLD,
    GST_RATE,
)


def _get_cart_summary(request, fulfillment_type='delivery'):
    cart = request.session.get('cart', {})
    if not isinstance(cart, dict):
        cart = {}

    item_ids = [int(k) for k in cart.keys() if str(k).isdigit()]
    menu_items = {m.id: m for m in MenuItem.objects.filter(id__in=item_ids, is_available=True)}

    rows = []
    subtotal = Decimal('0.00')
    total_qty = 0

    for item_id_str, qty in list(cart.items()):
        if not str(item_id_str).isdigit():
            continue
        item_id = int(item_id_str)
        qty = max(0, int(qty))
        item = menu_items.get(item_id)
        if not item or qty == 0:
            continue
        line_total = (item.price * qty).quantize(Decimal('0.01'))
        subtotal += line_total
        total_qty += qty
        rows.append({
            'item': item,
            'quantity': qty,
            'line_total': line_total,
        })

    promo_code = (request.session.get('promo_code') or '').upper().strip()
    promo_info = PROMO_CODES.get(promo_code) if promo_code else None
    discount_amount = Decimal('0.00')
    promo_valid = False
    promo_note = ''

    if promo_info and subtotal > 0:
        min_order = Decimal(str(promo_info['min_order']))
        if subtotal >= min_order:
            discount_amount = (
                subtotal * Decimal(str(promo_info['percent'])) / Decimal('100')
            ).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            promo_valid = True
            promo_note = promo_info['label']
        else:
            promo_note = f"Add ₹{int(min_order - subtotal)} more to unlock {promo_code}."
    elif promo_code and subtotal == 0:
        promo_note = ''

    taxable = max(Decimal('0.00'), subtotal - discount_amount)
    tax_amount = (taxable * Decimal(str(GST_RATE))).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    if fulfillment_type == 'delivery' and subtotal > 0 and subtotal < Decimal(str(FREE_DELIVERY_THRESHOLD)):
        delivery_fee = Decimal(str(DELIVERY_FEE))
    else:
        delivery_fee = Decimal('0.00')

    grand_total = (taxable + tax_amount + delivery_fee).quantize(Decimal('0.01'))

    return {
        'rows': rows,
        'total_qty': total_qty,
        'subtotal': subtotal,
        'promo_code': promo_code,
        'promo_valid': promo_valid,
        'promo_note': promo_note,
        'discount_amount': discount_amount,
        'tax_amount': tax_amount,
        'delivery_fee': delivery_fee,
        'grand_total': grand_total,
        'free_delivery_remaining': max(Decimal('0.00'), Decimal(str(FREE_DELIVERY_THRESHOLD)) - subtotal),
    }


def home_view(request):
    featured_items = MenuItem.objects.filter(
        is_available=True,
        is_home_exclusive=True,
    ).select_related('category')[:4]

    offers = Offer.objects.filter(is_active=True)[:2]
    reviews = Review.objects.filter(is_approved=True)[:3]
    avg_rating_data = Review.objects.filter(is_approved=True).aggregate(avg=Avg('rating'))
    avg_rating = round(avg_rating_data['avg'] or 4.9, 1)
    review_count = Review.objects.filter(is_approved=True).count()

    services = [
        {
            'icon': 'sparkles',
            'title': 'Private Events & Catering',
            'desc': 'Curated espresso bars, wooden pastry towers, and warm cookie platters for weddings, launches, and intimate gatherings.',
        },
        {
            'icon': 'cake',
            'title': 'Custom Cake Studio',
            'desc': 'Bespoke layered mocha, burnt Basque, and floral buttercream cakes baked to order with 48-hour notice.',
        },
        {
            'icon': 'coffee',
            'title': 'Morning Office Brew Drops',
            'desc': 'Thermal single-origin carafes paired with warm butter croissants and sea-salt cookie boxes delivered by 9:00 AM.',
        },
        {
            'icon': 'compass',
            'title': 'Weekend Tasting Workshops',
            'desc': 'Hands-on pour-over rituals, bean cupping, and sourdough starter sessions led by our head roaster every Saturday.',
        },
    ]

    return render(request, 'cafe/home.html', {
        'featured_items': featured_items,
        'offers': offers,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'review_count': review_count,
        'services': services,
        'promo_codes': PROMO_CODES,
    })


def menu_view(request):
    categories = Category.objects.filter(items__is_home_exclusive=False, items__is_available=True).distinct()
    selected_category = request.GET.get('category', '').strip()
    search_query = request.GET.get('q', '').strip()
    sort_by = request.GET.get('sort', 'default').strip()

    items_qs = MenuItem.objects.filter(
        is_available=True,
        is_home_exclusive=False,
    ).select_related('category')

    if selected_category and selected_category != 'all':
        items_qs = items_qs.filter(category__slug=selected_category)

    if search_query:
        items_qs = items_qs.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    if sort_by == 'price_asc':
        items_qs = items_qs.order_by('price', 'name')
    elif sort_by == 'price_desc':
        items_qs = items_qs.order_by('-price', 'name')
    else:
        items_qs = items_qs.order_by('category__display_order', 'id')

    # Group items by category when viewing All without search/price sort
    grouped_menu = []
    if (not selected_category or selected_category == 'all') and not search_query and sort_by == 'default':
        for cat in categories:
            cat_items = [i for i in items_qs if i.category_id == cat.id]
            if cat_items:
                grouped_menu.append((cat, cat_items))

    return render(request, 'cafe/menu.html', {
        'categories': categories,
        'items': items_qs,
        'grouped_menu': grouped_menu,
        'selected_category': selected_category or 'all',
        'search_query': search_query,
        'sort_by': sort_by,
        'promo_codes': PROMO_CODES,
    })


def about_view(request):
    milestones = [
        {'year': '2018', 'title': 'The First Wood Oven', 'desc': 'Started as a tiny weekend sourdough and brown-butter cookie table shared with twenty neighbors.'},
        {'year': '2020', 'title': 'Chikmagalur Direct Trade', 'desc': 'Partnered with family-owned shade-grown estates in Karnataka for seasonal single-origin Arabica lots.'},
        {'year': '2023', 'title': 'The Hearth & Crumb Flagship', 'desc': 'Opened our warm walnut-and-plaster coffeehouse uniting vintage craft, slow pours, and modern hospitality.'},
        {'year': 'Today', 'title': 'Baked Fresh Every Dawn', 'desc': 'Ovens fire at 4:30 AM daily so every cup, croissant, and cookie meets your table still warm.'},
    ]
    return render(request, 'cafe/about.html', {
        'milestones': milestones,
    })


def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        message_text = request.POST.get('message', '').strip()

        if not name or not email or not subject or not message_text:
            messages.error(request, 'Please fill in all required fields before sending.')
        else:
            ContactMessage.objects.create(
                name=name,
                email=email,
                phone=phone,
                subject=subject,
                message=message_text,
            )
            messages.success(
                request,
                'Thank you for reaching out! Our café team will reply within 24 hours.',
            )
            return redirect('contact')

    return render(request, 'cafe/contact.html')


def location_view(request):
    return render(request, 'cafe/location.html')


def help_view(request):
    faqs = [
        {
            'category': 'Ordering & Delivery',
            'items': [
                {
                    'q': 'How do I place an order online?',
                    'a': 'Browse our Menu or Home specials, add your favorite drinks and bakes to your cart, apply a promo code if you have one, and proceed to checkout. You will be asked to log in or register so your order history is saved securely.',
                },
                {
                    'q': 'What are your delivery charges and minimum order?',
                    'a': 'Local delivery is ₹45 and completely free on orders of ₹600 or above. Café counter pickup and dine-in pre-orders are always free with no minimum.',
                },
                {
                    'q': 'How can I apply a discount or promo code?',
                    'a': 'Open your Shopping Cart and enter codes like HEARTH20 (20% off ₹500+), CRUMB15 (15% off ₹300+), or FIRSTBREW10 (10% off any order) in the Promo Code box.',
                },
            ],
        },
        {
            'category': 'Food, Allergens & Customization',
            'items': [
                {
                    'q': 'Do you offer plant-based milk or eggless bakes?',
                    'a': 'Yes! Oat and almond milk are available for all espresso and iced drinks. Many of our cookies, sourdough snacks, and selected brownies are eggless—mention your preference in the checkout notes.',
                },
                {
                    'q': 'How far in advance should I order a custom cake or catering box?',
                    'a': 'Custom layered cakes and bulk cookie boxes require at least 48 hours notice. For weddings or large office coffee bars, please send us a note via the Contact page 7–10 days ahead.',
                },
            ],
        },
        {
            'category': 'Accounts & Order History',
            'items': [
                {
                    'q': 'Why do I need an account to check out?',
                    'a': 'Your existing HEARTH & CRUMB account lets us save your order receipts, status updates, and one-click reorder history safely in our database.',
                },
                {
                    'q': 'Where can I view my past orders?',
                    'a': 'Log in and click "Order History" from the user menu or your Account Dashboard to view every receipt and reorder favorites instantly.',
                },
                {
                    'q': 'What is your cancellation or refund policy?',
                    'a': 'Because drinks and bakes are prepared fresh to order, please contact us by phone within 10 minutes of placing an order if you need to change or cancel it.',
                },
            ],
        },
    ]
    return render(request, 'cafe/help.html', {'faqs': faqs})


def reviews_view(request):
    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '').strip()
        if not customer_name and request.user.is_authenticated:
            customer_name = request.user.get_full_name() or request.user.username
        rating_raw = request.POST.get('rating', '5')
        title = request.POST.get('title', '').strip()
        comment = request.POST.get('comment', '').strip()
        favorite_item = request.POST.get('favorite_item', '').strip()

        try:
            rating = max(1, min(5, int(rating_raw)))
        except ValueError:
            rating = 5

        if not customer_name or not title or not comment:
            messages.error(request, 'Please provide your name, review headline, and comment.')
        else:
            Review.objects.create(
                user=request.user if request.user.is_authenticated else None,
                customer_name=customer_name,
                rating=rating,
                title=title,
                comment=comment,
                favorite_item=favorite_item,
                is_approved=True,
            )
            messages.success(request, 'Thank you! Your review is now live on Hearth & Crumb.')
            return redirect('reviews')

    reviews = Review.objects.filter(is_approved=True)
    avg_rating_data = reviews.aggregate(avg=Avg('rating'))
    avg_rating = round(avg_rating_data['avg'] or 4.9, 1)
    menu_names = MenuItem.objects.filter(is_available=True).values_list('name', flat=True).order_by('name')

    return render(request, 'cafe/reviews.html', {
        'reviews': reviews,
        'avg_rating': avg_rating,
        'review_count': reviews.count(),
        'menu_names': menu_names,
    })


@require_POST
def cart_add_view(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id, is_available=True)
    try:
        qty = max(1, min(20, int(request.POST.get('quantity', 1))))
    except ValueError:
        qty = 1

    cart = request.session.get('cart', {})
    if not isinstance(cart, dict):
        cart = {}

    key = str(item.id)
    cart[key] = min(20, int(cart.get(key, 0)) + qty)
    request.session['cart'] = cart
    request.session.modified = True

    cart_count = sum(int(v) for v in cart.values())

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'ok': True,
            'message': f'Added {item.name} to your cart.',
            'cart_count': cart_count,
            'item_name': item.name,
        })

    messages.success(request, f'Added "{item.name}" to your cart.')
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'menu'
    return redirect(next_url)


@require_POST
def cart_update_view(request, item_id):
    cart = request.session.get('cart', {})
    if not isinstance(cart, dict):
        cart = {}

    key = str(item_id)
    action = request.POST.get('action', '')
    if key in cart:
        current = int(cart[key])
        if action == 'inc':
            cart[key] = min(20, current + 1)
        elif action == 'dec':
            if current <= 1:
                del cart[key]
            else:
                cart[key] = current - 1
        elif action == 'remove':
            del cart[key]
        else:
            try:
                qty = int(request.POST.get('quantity', current))
                if qty <= 0:
                    del cart[key]
                else:
                    cart[key] = min(20, qty)
            except ValueError:
                pass

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart')


@require_POST
def cart_clear_view(request):
    request.session['cart'] = {}
    request.session.pop('promo_code', None)
    request.session.modified = True
    messages.info(request, 'Your cart has been cleared.')
    return redirect('cart')


@require_POST
def cart_apply_promo_view(request):
    code = request.POST.get('promo_code', '').upper().strip()
    if not code:
        request.session.pop('promo_code', None)
        request.session.modified = True
        messages.info(request, 'Promo code removed.')
        return redirect('cart')

    if code not in PROMO_CODES:
        messages.error(request, f'"{code}" is not a valid promo code. Try HEARTH20, CRUMB15, or FIRSTBREW10.')
        return redirect('cart')

    request.session['promo_code'] = code
    request.session.modified = True
    summary = _get_cart_summary(request)
    if summary['promo_valid']:
        messages.success(request, f'Promo code {code} applied! You saved ₹{summary["discount_amount"]}.')
    else:
        messages.warning(request, summary['promo_note'])
    return redirect('cart')


def cart_view(request):
    summary = _get_cart_summary(request)
    return render(request, 'cafe/cart.html', {
        'summary': summary,
        'promo_codes': PROMO_CODES,
    })


@login_required(login_url='login')
def checkout_view(request):
    fulfillment_choice = request.POST.get('fulfillment_type', 'delivery') if request.method == 'POST' else 'delivery'
    summary = _get_cart_summary(request, fulfillment_type=fulfillment_choice)

    if not summary['rows']:
        messages.info(request, 'Your cart is empty. Add a brew or bake to check out.')
        return redirect('menu')

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        fulfillment_type = request.POST.get('fulfillment_type', 'delivery')
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        pincode = request.POST.get('pincode', '').strip()
        payment_method = request.POST.get('payment_method', 'cod')
        notes = request.POST.get('notes', '').strip()

        if fulfillment_type not in dict(Order.FULFILLMENT_CHOICES):
            fulfillment_type = 'delivery'
        if payment_method not in dict(Order.PAYMENT_CHOICES):
            payment_method = 'cod'

        if not customer_name or not email or not phone:
            messages.error(request, 'Please fill in your name, email, and phone number.')
        elif fulfillment_type == 'delivery' and (not address or not city or not pincode):
            messages.error(request, 'Please enter your delivery address, city, and PIN code.')
        else:
            order_number = f"HC-{uuid.uuid4().hex[:8].upper()}"
            order = Order.objects.create(
                order_number=order_number,
                user=request.user,
                customer_name=customer_name,
                email=email,
                phone=phone,
                fulfillment_type=fulfillment_type,
                address=address,
                city=city,
                pincode=pincode,
                payment_method=payment_method,
                promo_code=summary['promo_code'] if summary['promo_valid'] else '',
                subtotal=summary['subtotal'],
                discount_amount=summary['discount_amount'],
                tax_amount=summary['tax_amount'],
                delivery_fee=summary['delivery_fee'],
                total_amount=summary['grand_total'],
                status='placed',
                notes=notes,
            )

            for row in summary['rows']:
                OrderItem.objects.create(
                    order=order,
                    menu_item=row['item'],
                    item_name=row['item'].name,
                    unit_price=row['item'].price,
                    quantity=row['quantity'],
                    line_total=row['line_total'],
                )

            request.session['cart'] = {}
            request.session.pop('promo_code', None)
            request.session.modified = True

            messages.success(request, f'Order {order.order_number} confirmed! Thank you for ordering from Hearth & Crumb.')
            return redirect('order_detail', order_number=order.order_number)

    return render(request, 'cafe/checkout.html', {
        'summary': summary,
        'delivery_fee_value': DELIVERY_FEE,
        'free_delivery_threshold': FREE_DELIVERY_THRESHOLD,
    })


@login_required(login_url='login')
def order_history_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'cafe/order_history.html', {'orders': orders})


@login_required(login_url='login')
def order_detail_view(request, order_number):
    order = get_object_or_404(
        Order.objects.prefetch_related('items__menu_item'),
        order_number=order_number,
        user=request.user,
    )
    return render(request, 'cafe/order_detail.html', {'order': order})


@login_required(login_url='login')
@require_POST
def reorder_view(request, order_number):
    order = get_object_or_404(Order.objects.prefetch_related('items'), order_number=order_number, user=request.user)
    cart = request.session.get('cart', {})
    if not isinstance(cart, dict):
        cart = {}

    added = 0
    for oi in order.items.all():
        if oi.menu_item_id and MenuItem.objects.filter(id=oi.menu_item_id, is_available=True).exists():
            key = str(oi.menu_item_id)
            cart[key] = min(20, int(cart.get(key, 0)) + oi.quantity)
            added += 1

    request.session['cart'] = cart
    request.session.modified = True
    if added:
        messages.success(request, f'Added items from order {order.order_number} back to your cart.')
    else:
        messages.warning(request, 'Those items are currently unavailable.')
    return redirect('cart')


@require_POST
def newsletter_subscribe_view(request):
    email = request.POST.get('email', '').strip().lower()
    if email and '@' in email:
        _, created = NewsletterSubscriber.objects.get_or_create(email=email)
        if created:
            messages.success(request, 'Welcome to the Hearth & Crumb journal! Watch for seasonal bake notes.')
        else:
            messages.info(request, 'You are already subscribed to our café journal.')
    else:
        messages.error(request, 'Please enter a valid email address.')
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'home'
    return redirect(next_url)
