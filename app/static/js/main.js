/**
 * Luxury Hotels - Main JavaScript
 */

// ============================================================
// DARK MODE
// ============================================================
(function initTheme() {
  const saved = localStorage.getItem('luxuryTheme') || 'dark';
  document.documentElement.setAttribute('data-theme', saved);
})();

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('luxuryTheme', next);
  updateThemeIcon(next);
}

function updateThemeIcon(theme) {
  const icon = document.getElementById('themeIcon');
  const label = document.getElementById('themeLabel');
  if (!icon) return;
  if (theme === 'dark') {
    icon.className = 'bi bi-sun-fill';
    if (label) label.textContent = 'Light';
  } else {
    icon.className = 'bi bi-moon-fill';
    if (label) label.textContent = 'Dark';
  }
}

document.addEventListener('DOMContentLoaded', function () {
  const currentTheme = document.documentElement.getAttribute('data-theme');
  updateThemeIcon(currentTheme);
});

// ============================================================
// NAVBAR SCROLL EFFECT
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const navbar = document.querySelector('.navbar-luxury');
  if (navbar) {
    window.addEventListener('scroll', function () {
      if (window.scrollY > 50) {
        navbar.style.boxShadow = '0 4px 40px rgba(0,0,0,0.25)';
      } else {
        navbar.style.boxShadow = '0 2px 30px rgba(0,0,0,0.15)';
      }
    });
  }
});

// ============================================================
// AUTO-DISMISS FLASH MESSAGES
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const alerts = document.querySelectorAll('.alert-luxury');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-10px)';
      setTimeout(function () { alert.remove(); }, 500);
    }, 5000);
  });
});

// ============================================================
// BOOKING PRICE CALCULATOR
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const checkInInput = document.getElementById('check_in');
  const checkOutInput = document.getElementById('check_out');
  const nightsDisplay = document.getElementById('calc-nights');
  const subtotalDisplay = document.getElementById('calc-subtotal');
  const taxDisplay = document.getElementById('calc-tax');
  const totalDisplay = document.getElementById('calc-total');
  const pricePerNight = parseFloat(document.getElementById('price-per-night')?.dataset.price || 0);
  const taxRate = parseFloat(document.getElementById('price-per-night')?.dataset.tax || 0.15);
  const serviceFee = parseFloat(document.getElementById('price-per-night')?.dataset.service || 20);

  function calculatePrice() {
    if (!checkInInput || !checkOutInput) return;
    const checkIn = new Date(checkInInput.value);
    const checkOut = new Date(checkOutInput.value);
    if (isNaN(checkIn) || isNaN(checkOut) || checkOut <= checkIn) {
      if (nightsDisplay) nightsDisplay.textContent = '0';
      return;
    }
    const nights = Math.ceil((checkOut - checkIn) / (1000 * 60 * 60 * 24));
    const subtotal = pricePerNight * nights;
    const tax = subtotal * taxRate;
    const total = subtotal + tax + serviceFee;

    if (nightsDisplay) nightsDisplay.textContent = nights;
    if (subtotalDisplay) subtotalDisplay.textContent = '$' + subtotal.toFixed(2);
    if (taxDisplay) taxDisplay.textContent = '$' + tax.toFixed(2);
    if (totalDisplay) totalDisplay.textContent = '$' + total.toFixed(2);
  }

  if (checkInInput) checkInInput.addEventListener('change', calculatePrice);
  if (checkOutInput) checkOutInput.addEventListener('change', calculatePrice);

  // Set minimum dates
  const today = new Date().toISOString().split('T')[0];
  if (checkInInput) checkInInput.min = today;
  if (checkOutInput) checkOutInput.min = today;

  if (checkInInput) {
    checkInInput.addEventListener('change', function () {
      if (checkOutInput) checkOutInput.min = this.value;
    });
  }
});

// ============================================================
// PAYMENT METHOD SWITCHER
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const paymentTabs = document.querySelectorAll('.payment-tab');
  const paymentMethodSelect = document.getElementById('payment_method');
  const cardFields = document.getElementById('card-fields');
  const paypalFields = document.getElementById('paypal-fields');
  const cashInfo = document.getElementById('cash-info');

  function showPaymentSection(method) {
    if (cardFields) cardFields.style.display = method === 'Credit Card' ? 'block' : 'none';
    if (paypalFields) paypalFields.style.display = method === 'PayPal' ? 'block' : 'none';
    if (cashInfo) cashInfo.style.display = method === 'Cash Payment' ? 'block' : 'none';
  }

  paymentTabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      paymentTabs.forEach(t => t.classList.remove('active'));
      this.classList.add('active');
      const method = this.dataset.method;
      if (paymentMethodSelect) paymentMethodSelect.value = method;
      showPaymentSection(method);
    });
  });

  if (paymentMethodSelect) {
    paymentMethodSelect.addEventListener('change', function () {
      showPaymentSection(this.value);
    });
    showPaymentSection(paymentMethodSelect.value);
  }
});

// ============================================================
// CARD NUMBER FORMATTING
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const cardNumberInput = document.getElementById('card_number');
  if (cardNumberInput) {
    cardNumberInput.addEventListener('input', function () {
      let value = this.value.replace(/\D/g, '').substring(0, 16);
      value = value.replace(/(\d{4})(?=\d)/g, '$1 ');
      this.value = value;
    });
  }

  const cvvInput = document.getElementById('card_cvv');
  if (cvvInput) {
    cvvInput.addEventListener('input', function () {
      this.value = this.value.replace(/\D/g, '').substring(0, 4);
    });
  }

  const expiryInput = document.getElementById('card_expiry');
  if (expiryInput) {
    expiryInput.addEventListener('input', function () {
      let value = this.value.replace(/\D/g, '').substring(0, 4);
      if (value.length >= 2) value = value.substring(0, 2) + '/' + value.substring(2);
      this.value = value;
    });
  }
});

// ============================================================
// STATS COUNTER ANIMATION
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const counters = document.querySelectorAll('.stat-number[data-count]');
  
  const animateCounter = (el) => {
    const target = parseInt(el.getAttribute('data-count'));
    const duration = 2000;
    const step = target / (duration / 16);
    let current = 0;
    const timer = setInterval(() => {
      current += step;
      if (current >= target) {
        current = target;
        clearInterval(timer);
      }
      el.textContent = Math.floor(current).toLocaleString() + (el.dataset.suffix || '');
    }, 16);
  };

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        animateCounter(entry.target);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  counters.forEach(c => observer.observe(c));
});

// ============================================================
// SCROLL REVEAL ANIMATION (Cards, sections)
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const revealEls = document.querySelectorAll('.reveal-on-scroll');
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('revealed');
        revealObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });
  revealEls.forEach(el => revealObserver.observe(el));
});

// ============================================================
// NEWSLETTER FORM (AJAX Submit)
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[id="newsletter-form"]').forEach(function(newsletterForm) {
    newsletterForm.addEventListener('submit', function (e) {
      e.preventDefault();
      const emailInput = this.querySelector('input[type="email"]');
      const btn = this.querySelector('button');
      const email = emailInput.value.trim();
      if (!email) return;

      const originalHTML = btn.innerHTML;
      btn.innerHTML = '<i class="bi bi-hourglass-split"></i>';
      btn.disabled = true;

      const formData = new FormData();
      formData.append('email', email);

      // Get CSRF token
      const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content || '';

      fetch('/newsletter/subscribe', {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': csrfToken
        },
        body: formData
      })
      .then(r => r.json())
      .then(data => {
        btn.innerHTML = '<i class="bi bi-check-lg"></i> Subscribed!';
        btn.style.background = '#10b981';
        emailInput.value = '';
        setTimeout(() => {
          btn.innerHTML = originalHTML;
          btn.style.background = '';
          btn.disabled = false;
        }, 3000);
      })
      .catch(() => {
        btn.innerHTML = originalHTML;
        btn.disabled = false;
      });
    });
  });
});

// ============================================================
// TOOLTIP INITIALIZATION (Bootstrap)
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipEls.forEach(el => new bootstrap.Tooltip(el));
});

// ============================================================
// STAR RATING UI (review form)
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
  const stars = document.querySelectorAll('.star-rating-input label');
  stars.forEach(star => {
    star.addEventListener('mouseenter', function () {
      const value = this.previousElementSibling?.value;
      stars.forEach(s => {
        s.style.color = s.previousElementSibling?.value <= value ? '#C9A227' : '#ADB5BD';
      });
    });
    star.addEventListener('mouseleave', function () {
      stars.forEach(s => { s.style.color = ''; });
    });
  });
});
