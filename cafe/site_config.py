"""
Editable café configuration and location placeholders for HEARTH & CRUMB.
Update the values below with your actual café address, contact details,
opening hours, and Google Maps coordinates.
"""

CAFE_INFO = {
    'name': 'HEARTH & CRUMB',
    'tagline': 'Artisan Coffee, Warm Hearth & Small-Batch Bakes',
    'short_description': (
        'A rustic neighborhood coffeehouse and bakery crafting single-estate '
        'Indian espresso, slow-fermented breads, and warm butter cookies daily.'
    ),
    # Editable Address Placeholders
    'address_line1': '[Your Street No. & Building Name — Edit in cafe/site_config.py]',
    'address_line2': '[Your Neighborhood / Landmark, e.g. Indiranagar 12th Main]',
    'city': '[Your City]',
    'state': '[Your State]',
    'pincode': '[PIN Code]',
    'full_address_display': (
        '[No. 42, Your Street Name, Near Your Landmark, '
        'Your City, State — 000000]'
    ),
    # Editable Contact Placeholders
    'phone_display': '+91 [00000 00000]',
    'phone_href': 'tel:+910000000000',
    'email': 'hello@hearthandcrumb.example',
    'instagram': '@hearthandcrumb.cafe',
    'whatsapp_display': '+91 [00000 00000]',
    # Editable Opening Hours
    'hours_short': 'Daily · 7:30 AM – 10:30 PM',
    'opening_hours': [
        {'days': 'Monday – Thursday', 'hours': '7:30 AM – 10:00 PM', 'note': 'Morning bake out by 8:00 AM'},
        {'days': 'Friday', 'hours': '7:30 AM – 11:00 PM', 'note': 'Acoustic evening from 7:00 PM'},
        {'days': 'Saturday', 'hours': '8:00 AM – 11:00 PM', 'note': 'Weekend brunch & pour-over bar'},
        {'days': 'Sunday', 'hours': '8:00 AM – 10:00 PM', 'note': 'Slow roast flights all day'},
    ],
    # Editable Google Maps Coordinates & Links (Replace with your real coordinates or Place URL)
    'map_lat': '12.9716',
    'map_lng': '77.5946',
    'map_query_label': 'Hearth+%26+Crumb+Cafe',
    'google_maps_embed_url': (
        'https://maps.google.com/maps?q=12.9716,77.5946&z=15&output=embed'
    ),
    'google_directions_url': (
        'https://www.google.com/maps/dir/?api=1&destination=12.9716,77.5946'
    ),
    'parking_note': 'Complimentary valet & dedicated bicycle rack beside the side courtyard.',
    'accessibility_note': 'Step-free wooden ramp entrance, wide aisle seating, and warm restroom access.',
    'transit_note': 'Replace with your nearest metro station, bus stop, or landmark directions.',
}

PROMO_CODES = {
    'HEARTH20': {
        'percent': 20,
        'min_order': 500,
        'label': '20% off orders above ₹500',
    },
    'CRUMB15': {
        'percent': 15,
        'min_order': 300,
        'label': '15% off bakery boxes & orders above ₹300',
    },
    'FIRSTBREW10': {
        'percent': 10,
        'min_order': 0,
        'label': '10% off your welcome brew order',
    },
}

DELIVERY_FEE = 45
FREE_DELIVERY_THRESHOLD = 600
GST_RATE = 0.05  # 5% GST
