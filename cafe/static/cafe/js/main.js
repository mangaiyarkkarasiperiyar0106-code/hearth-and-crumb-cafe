/* HEARTH & CRUMB — Interactive UI Helpers */

function showToast(message) {
    var toast = document.getElementById('hc-toast');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'hc-toast';
        toast.className = 'hc-toast';
        document.body.appendChild(toast);
    }
    toast.innerHTML = '<span style="color:#D69C62;">✦</span> ' + message;
    toast.classList.add('show');
    clearTimeout(window._hcToastTimer);
    window._hcToastTimer = setTimeout(function () {
        toast.classList.remove('show');
    }, 3000);
}

function copyPromoCode(code) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(code).then(function () {
            showToast('Promo code <strong>' + code + '</strong> copied!');
        }).catch(function () {
            showToast('Use promo code <strong>' + code + '</strong> at cart!');
        });
    } else {
        showToast('Use promo code <strong>' + code + '</strong> at cart!');
    }
}

document.addEventListener('DOMContentLoaded', function () {
    // Sticky header shadow
    var header = document.querySelector('.site-header');
    if (header) {
        window.addEventListener('scroll', function () {
            header.classList.toggle('scrolled', window.scrollY > 18);
        });
    }

    // Mobile drawer toggle
    var navToggle = document.getElementById('nav-toggle');
    var mobileDrawer = document.getElementById('mobile-drawer');
    if (navToggle && mobileDrawer) {
        navToggle.addEventListener('click', function () {
            mobileDrawer.classList.toggle('open');
        });
    }

    // User dropdown toggle
    var userMenu = document.querySelector('.user-menu');
    var userTrigger = document.querySelector('.user-trigger');
    if (userMenu && userTrigger) {
        userTrigger.addEventListener('click', function (e) {
            e.stopPropagation();
            userMenu.classList.toggle('open');
        });
        document.addEventListener('click', function () {
            userMenu.classList.remove('open');
        });
    }

    // Dismiss flash messages
    document.querySelectorAll('.flash-close').forEach(function (btn) {
        btn.addEventListener('click', function () {
            btn.parentElement.remove();
        });
    });
    setTimeout(function () {
        document.querySelectorAll('.flash-msg').forEach(function (el) {
            el.style.opacity = '0';
            el.style.transition = 'opacity 0.4s ease';
            setTimeout(function () { el.remove(); }, 420);
        });
    }, 5000);

    // FAQ accordion
    document.querySelectorAll('.faq-question').forEach(function (btn) {
        btn.addEventListener('click', function () {
            var item = btn.parentElement;
            item.classList.toggle('open');
        });
    });

    // AJAX Add-to-Cart forms
    document.querySelectorAll('form.ajax-cart-form').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            e.preventDefault();
            var btn = form.querySelector('button[type="submit"]');
            var originalText = btn ? btn.textContent : '';
            if (btn) {
                btn.disabled = true;
                btn.textContent = 'Adding...';
            }

            fetch(form.action, {
                method: 'POST',
                body: new FormData(form),
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                },
            })
            .then(function (res) { return res.json(); })
            .then(function (data) {
                if (data && data.ok) {
                    document.querySelectorAll('.cart-badge').forEach(function (badge) {
                        badge.textContent = data.cart_count;
                        badge.classList.add('pulse');
                        setTimeout(function () { badge.classList.remove('pulse'); }, 280);
                    });
                    showToast(data.message);
                    if (btn) {
                        btn.textContent = 'Added ✓';
                        setTimeout(function () {
                            btn.textContent = originalText;
                            btn.disabled = false;
                        }, 950);
                    }
                } else {
                    form.submit();
                }
            })
            .catch(function () {
                form.submit();
            });
        });
    });

    // Checkout fulfillment toggle for delivery address section
    var fulfillmentRadios = document.querySelectorAll('input[name="fulfillment_type"]');
    var deliveryFields = document.getElementById('delivery-address-fields');
    function syncFulfillmentUI() {
        var checked = document.querySelector('input[name="fulfillment_type"]:checked');
        if (!deliveryFields || !checked) return;
        var isDelivery = checked.value === 'delivery';
        deliveryFields.style.display = isDelivery ? 'block' : 'none';
        deliveryFields.querySelectorAll('input, textarea').forEach(function (inp) {
            inp.required = isDelivery;
        });
    }
    if (fulfillmentRadios.length) {
        fulfillmentRadios.forEach(function (r) {
            r.addEventListener('change', syncFulfillmentUI);
        });
        syncFulfillmentUI();
    }
});
