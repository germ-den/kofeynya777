// Hamburger menu toggle
document.addEventListener('DOMContentLoaded', function() {
    const hamburger = document.getElementById('hamburger');
    const navLinks = document.querySelector('.nav-links');

    if (hamburger && navLinks) {
        hamburger.addEventListener('click', function() {
            hamburger.classList.toggle('active');
            navLinks.classList.toggle('active');
        });
    }

    // Navbar scroll effect
    const navbar = document.getElementById('navbar');
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    initCoffeeMapSection();

    // Load cart count on page load
    loadCartCount();
});

function initCoffeeMapSection() {
    const pins = document.querySelectorAll('.map-pin');
    const items = document.querySelectorAll('.map-item');
    if (!pins.length || !items.length) {
        return;
    }

    const activateRegion = (region) => {
        pins.forEach(pin => {
            pin.classList.toggle('active', pin.dataset.target === region);
        });
        items.forEach(item => {
            item.classList.toggle('active', item.dataset.source === region);
        });
    };

    pins.forEach(pin => {
        pin.addEventListener('click', () => {
            activateRegion(pin.dataset.target);
        });
    });

    items.forEach(item => {
        item.addEventListener('click', () => {
            activateRegion(item.dataset.source);
            const pin = document.querySelector(`.map-pin[data-target="${item.dataset.source}"]`);
            if (pin) {
                pin.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        });
    });

    activateRegion('brazil');
}

// Load cart count
function loadCartCount() {
    fetch('/api/cart/count/', {
        method: 'GET',
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.count > 0) {
            updateCartCounter(data.count);
        }
    })
    .catch(error => {
        console.error('Error loading cart count:', error);
    });
}

// Update cart counter
function updateCartCounter(count) {
    const counter = document.getElementById('cart-counter');
    if (counter) {
        counter.textContent = count;
        counter.style.display = count > 0 ? 'inline' : 'none';
    }
}

// Get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Menu filtering function
function filterMenu(category) {
    const cards = document.querySelectorAll('.menu-card');
    const buttons = document.querySelectorAll('.category-btn');

    // Update active button
    buttons.forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');

    // Filter cards
    cards.forEach(card => {
        if (category === 'all' || card.dataset.category == category) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

// Modal functions
function openModal(id, name, price, description, imageUrl) {
    // Implementation for modal
    console.log('Open modal for:', name);
}