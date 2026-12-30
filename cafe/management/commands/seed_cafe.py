from decimal import Decimal
from django.core.management.base import BaseCommand
from cafe.models import Category, MenuItem, Offer, Review


CATEGORIES = [
    ('Coffee', 'coffee', 'Single-estate Chikmagalur espresso, hand pours, and signature hot roasts.', 1),
    ('Iced Drinks', 'iced-drinks', 'Slow-steeped cold brews, botanical tonics, and velvety chilled espressos.', 2),
    ('Cookies', 'cookies', 'Baked warm in small batches with cultured butter, dark couverture, and sea salt.', 3),
    ('Cakes', 'cakes', 'Rustic layered sponges, espresso buttercream, and caramelized cheesecakes.', 4),
    ('Pastries', 'pastries', 'Laminated French butter layers, cardamom knots, and seasonal fruit danishes.', 5),
    ('Brownies', 'brownies', 'Dense crackle-top cocoa squares, caramel swirls, and nutty blondies.', 6),
    ('Desserts', 'desserts', 'Classic Italian coffee sweets, silky tarts, and plated indulgence.', 7),
    ('Snacks', 'snacks', 'Warm sourdough toasts, savory melts, and herb-crusted focaccia bites.', 8),
    ('House Specials', 'specials', 'Seasonal Hearth & Crumb creations featured exclusively on our front page.', 9),
]

MENU_ITEMS = [
    # --- 4 Home-Exclusive Featured Specials (unique photos never repeated on Menu page) ---
    ('specials', 'Maple Pecan Cinnamon Roll', 'maple-pecan-cinnamon-roll',
     'Pillow-soft brioche spiral glazed with warm maple cream cheese icing and toasted pecans.',
     '230.00', 'cafe/images/feat_cinnamon_roll.jpg', 'House Favorite', True, True, True, 10),
    ('specials', 'Golden Brioche French Toast', 'golden-brioche-french-toast',
     'Thick-cut caramelized sourdough brioche topped with whipped vanilla mascarpone and berry honey.',
     '320.00', 'cafe/images/feat_brioche_toast.jpg', 'Chef Signature', True, True, True, 14),
    ('specials', 'Heritage Espresso Flight', 'heritage-espresso-flight',
     'A tasting trio of single-estate espresso, velvety cortado, and slow-steeped cold brew on walnut board.',
     '360.00', 'cafe/images/feat_mocha_flight.jpg', 'Limited Daily', True, True, True, 12),
    ('specials', 'Rustic Honey Peach Galette', 'rustic-honey-peach-galette',
     'Flaky hand-crimped butter crust cradling spiced caramelized orchard peaches and wildflower honey.',
     '280.00', 'cafe/images/feat_galette.jpg', 'Seasonal Bake', True, True, True, 10),

    # --- Coffee (3) ---
    ('coffee', 'Caramel Velvet Latte', 'caramel-velvet-latte',
     'Double-shot house roast folded into micro-foamed milk with house-made salted caramel drizzle.',
     '240.00', 'cafe/images/menu_velvet_latte.jpg', 'Bestseller', True, False, True, 6),
    ('coffee', 'Spiced Mocha Roast', 'spiced-mocha-roast',
     'Rich espresso blended with 70% dark Belgian cocoa, steamed milk, and warm Ceylon cinnamon.',
     '260.00', 'cafe/images/menu_cinnamon_mocha.jpg', 'Popular', False, False, True, 7),
    ('coffee', 'Artisan Pour-Over', 'artisan-pour-over',
     'Hand-poured Chikmagalur single-estate Arabica with notes of roasted almond, honey, and dark cherry.',
     '210.00', 'cafe/images/menu_pour_over.jpg', 'Single Origin', False, False, True, 8),

    # --- Iced Drinks (3) ---
    ('iced-drinks', 'Iced Madagascar Vanilla Latte', 'iced-madagascar-vanilla-latte',
     'Chilled espresso ribboned over organic milk, crystal ice, and real Madagascar vanilla bean syrup.',
     '250.00', 'cafe/images/menu_iced_vanilla_latte.jpg', 'Refreshing', False, False, True, 5),
    ('iced-drinks', 'Orange Cold Brew Tonic', 'orange-cold-brew-tonic',
     '18-hour slow-steeped cold brew layered gently over crisp tonic water, dried orange, and rosemary.',
     '270.00', 'cafe/images/menu_cold_brew_tonic.jpg', 'House Brew', True, False, True, 5),
    ('iced-drinks', 'Roasted Hazelnut Frappe', 'roasted-hazelnut-frappe',
     'Velvety blended espresso with toasted hazelnut praline, light chantilly cream, and crushed nuts.',
     '290.00', 'cafe/images/menu_iced_hazelnut_frappe.jpg', 'Iced Treat', False, False, True, 6),

    # --- Cookies (3) ---
    ('cookies', 'Brown Butter Sea Salt Cookie', 'brown-butter-sea-salt-cookie',
     'Crisp caramelized edges, chewy golden center, dark chocolate puddles, and flaky Maldon sea salt.',
     '130.00', 'cafe/images/menu_sea_salt_cookie.jpg', 'Bestseller', True, False, True, 3),
    ('cookies', 'Double Dark Fudge Cookie', 'double-dark-fudge-cookie',
     'Intense Dutch-process cocoa dough generously stuffed with molten 70% dark chocolate chunks.',
     '140.00', 'cafe/images/menu_double_choco_cookie.jpg', 'Rich Cocoa', False, False, True, 3),
    ('cookies', 'Honey Oat & Pecan Cookie', 'honey-oat-pecan-cookie',
     'Hearty rolled oats baked with wildflower honey, toasted pecans, and a whisper of warm nutmeg.',
     '135.00', 'cafe/images/menu_oat_pecan_cookie.jpg', 'Wholesome', False, False, True, 3),

    # --- Cakes (3) ---
    ('cakes', 'Mocha Espresso Layer Cake', 'mocha-espresso-layer-cake',
     'Three plush chocolate sponge layers filled with whipped espresso mascarpone and roasted cocoa nibs.',
     '320.00', 'cafe/images/menu_espresso_cake.jpg', 'Signature', False, False, True, 4),
    ('cakes', 'Spiced Carrot Walnut Cake', 'spiced-carrot-walnut-cake',
     'Moist heritage carrot sponge studded with toasted walnuts, tangy cream cheese frosting, and cinnamon.',
     '290.00', 'cafe/images/menu_carrot_walnut_cake.jpg', 'Classic', False, False, True, 4),
    ('cakes', 'Burnt Basque Cheesecake', 'burnt-basque-cheesecake',
     'Deeply caramelized crust with a silky custard-soft center, plated alongside warm berry compote.',
     '340.00', 'cafe/images/menu_burnt_basque.jpg', 'Chef Choice', False, False, True, 5),

    # --- Pastries (3) ---
    ('pastries', 'Heritage Butter Croissant', 'heritage-butter-croissant',
     '27-layer laminated French cultured-butter pastry baked golden for shattering crisp honeycomb flakes.',
     '160.00', 'cafe/images/menu_butter_croissant.jpg', 'Daily Bake', False, False, True, 3),
    ('pastries', 'Swedish Cardamom Knot', 'swedish-cardamom-knot',
     'Hand-twisted brioche dough swirled with freshly crushed green cardamom butter and pearl sugar.',
     '175.00', 'cafe/images/menu_cardamom_bun.jpg', 'Warm Spice', False, False, True, 3),
    ('pastries', 'Toasted Almond Pear Danish', 'toasted-almond-pear-danish',
     'Crisp puff pastry shell filled with roasted almond frangipane and honey-poached pear slices.',
     '195.00', 'cafe/images/menu_almond_danish.jpg', 'Seasonal', False, False, True, 4),

    # --- Brownies (3) ---
    ('brownies', 'Classic Walnut Fudge Brownie', 'classic-walnut-fudge-brownie',
     'Dense crackle-top dark chocolate brownie folded generously with roasted Kashmiri walnuts.',
     '190.00', 'cafe/images/menu_fudge_brownie.jpg', 'Bestseller', False, False, True, 3),
    ('brownies', 'Salted Caramel Swirl Brownie', 'salted-caramel-swirl-brownie',
     'Fudgy espresso-kissed cocoa square ribboned with golden house-cooked salted caramel.',
     '210.00', 'cafe/images/menu_salted_caramel_brownie.jpg', 'Indulgent', False, False, True, 3),
    ('brownies', 'Espresso Hazelnut Blondie', 'espresso-hazelnut-blondie',
     'Chewy brown-sugar butter bar laced with roasted espresso, hazelnuts, and caramelized white chocolate.',
     '195.00', 'cafe/images/menu_hazelnut_blondie.jpg', 'Nutty', False, False, True, 3),

    # --- Desserts (3) ---
    ('desserts', 'Artisan Espresso Tiramisu', 'artisan-espresso-tiramisu',
     'House savoiardi soaked in dark espresso layered with airy mascarpone cream and bittersweet cocoa.',
     '310.00', 'cafe/images/menu_tiramisu.jpg', 'House Classic', False, False, True, 5),
    ('desserts', 'Vanilla Bean Affogato', 'vanilla-bean-affogato',
     'Silky Madagascar vanilla gelato drowned in a steaming double ristretto alongside crisp almond biscotti.',
     '260.00', 'cafe/images/menu_affogato.jpg', 'Hot & Cold', False, False, True, 5),
    ('desserts', 'Dark Ganache Hazelnut Tart', 'dark-ganache-hazelnut-tart',
     'Crisp cocoa shortcrust tart shell filled with velvet 70% dark chocolate ganache and roasted hazelnuts.',
     '285.00', 'cafe/images/menu_choco_tart.jpg', 'Decadent', False, False, True, 4),

    # --- Snacks (3) ---
    ('snacks', 'Herb Sourdough Avocado Toast', 'herb-sourdough-avocado-toast',
     'Charred country sourdough layered with smashed avocado, blistered cherry tomatoes, and toasted seeds.',
     '275.00', 'cafe/images/menu_sourdough_avocado.jpg', 'All-Day', False, False, True, 10),
    ('snacks', 'Caramelized Onion Melts', 'caramelized-onion-melts',
     'Golden griddled sourdough filled with aged cheddar, balsamic sweet onions, and fresh garden thyme.',
     '295.00', 'cafe/images/menu_truffle_grilled_cheese.jpg', 'Hot Press', False, False, True, 12),
    ('snacks', 'Rosemary Garlic Focaccia Bites', 'rosemary-garlic-focaccia-bites',
     'Warm olive-oil focaccia squares studded with rosemary and sea salt, served with whipped herb butter.',
     '230.00', 'cafe/images/menu_rosemary_focaccia.jpg', 'Shareable', False, False, True, 8),
]

OFFERS = [
    {
        'title': 'The Morning Ritual Combo',
        'code': 'FIRSTBREW10',
        'discount_percent': 10,
        'min_order': Decimal('0.00'),
        'description': 'Save 10% on any order — perfect with our signature Caramel Velvet Latte and warm butter croissant.',
        'badge_label': '10% Off · No Minimum',
        'image': 'cafe/images/offer_morning_combo.jpg',
        'valid_until': 'Every morning, 7:30 AM – 11:30 AM',
        'display_order': 1,
    },
    {
        'title': 'Warm Artisan Cookie Box',
        'code': 'CRUMB15',
        'discount_percent': 15,
        'min_order': Decimal('300.00'),
        'description': 'Mix and match six warm bakery cookies or pastries and enjoy 15% off orders above ₹300.',
        'badge_label': '15% Off · Bakery Boxes',
        'image': 'cafe/images/offer_cookie_box.jpg',
        'valid_until': 'Valid all week on Dine-in & Delivery',
        'display_order': 2,
    },
    {
        'title': 'Evening Hearth Feast',
        'code': 'HEARTH20',
        'discount_percent': 20,
        'min_order': Decimal('500.00'),
        'description': 'Gathering with friends or stocking the pantry? Unlock 20% off orders of ₹500 and above.',
        'badge_label': '20% Off · ₹500+',
        'image': '',
        'valid_until': 'Limited seasonal celebration',
        'display_order': 3,
    },
]

REVIEWS = [
    {
        'customer_name': 'Ananya Rao',
        'rating': 5,
        'title': 'Warmest coffeehouse corner in town',
        'comment': 'The moment you walk past the walnut doorway, the aroma of brown butter cookies and freshly ground Chikmagalur beans feels like home. Their Caramel Velvet Latte is pure silk.',
        'favorite_item': 'Caramel Velvet Latte',
    },
    {
        'customer_name': 'Rohan Kulkarni',
        'rating': 5,
        'title': 'Best Basque cheesecake & cold brew tonic',
        'comment': 'Creamy, deeply caramelized edges, and not overly sweet. Paired with the Orange Cold Brew Tonic it is my weekend ritual. Staff remembers every regular by name.',
        'favorite_item': 'Burnt Basque Cheesecake',
    },
    {
        'customer_name': 'Meera Krishnan',
        'rating': 5,
        'title': 'A cookie box everyone fought over',
        'comment': 'Ordered the mixed box with CRUMB15 for our studio team and the Brown Butter Sea Salt cookies vanished in five minutes. Warm, crisp edges, gooey center — flawless.',
        'favorite_item': 'Brown Butter Sea Salt Cookie',
    },
    {
        'customer_name': 'Kabir Mehta',
        'rating': 4,
        'title': 'Rustic calm and extraordinary sourdough',
        'comment': 'Came for an afternoon pour-over, stayed for the caramelized onion melt. Lovely natural lighting, wooden textures, and genuinely thoughtful music.',
        'favorite_item': 'Caramelized Onion Melts',
    },
]


class Command(BaseCommand):
    help = 'Seed HEARTH & CRUMB categories, 28 unique menu items, offers, and customer reviews.'

    def handle(self, *args, **options):
        cat_map = {}
        for name, slug, desc, order in CATEGORIES:
            cat, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={'name': name, 'description': desc, 'display_order': order},
            )
            cat_map[slug] = cat

        for (cat_slug, name, slug, desc, price, image, badge, is_featured, is_home_exclusive, is_veg, prep) in MENU_ITEMS:
            MenuItem.objects.update_or_create(
                slug=slug,
                defaults={
                    'category': cat_map[cat_slug],
                    'name': name,
                    'description': desc,
                    'price': Decimal(price),
                    'image': image,
                    'badge': badge,
                    'is_featured': is_featured,
                    'is_home_exclusive': is_home_exclusive,
                    'is_veg': is_veg,
                    'is_available': True,
                    'prep_time_mins': prep,
                },
            )

        for offer in OFFERS:
            Offer.objects.update_or_create(
                code=offer['code'],
                defaults=offer,
            )

        if Review.objects.count() == 0:
            for r in REVIEWS:
                Review.objects.create(**r, is_approved=True)

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {Category.objects.count()} categories, '
            f'{MenuItem.objects.count()} menu items, '
            f'{Offer.objects.count()} offers, '
            f'{Review.objects.count()} reviews.'
        ))
