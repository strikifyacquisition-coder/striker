/* ============================================================
   STRIKER ACQUISITION GROUP — Contact Form
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  initTierPreSelect();
  initFormValidation();
});

/* --- Pre-select service tier from URL param --- */
function initTierPreSelect() {
  const params = new URLSearchParams(window.location.search);
  const tier = params.get('tier');
  const serviceSelect = document.getElementById('service');

  if (tier && serviceSelect) {
    const option = serviceSelect.querySelector(`option[value="${tier}"]`);
    if (option) {
      serviceSelect.value = tier;
    }
  }
}

/* --- Form Validation & Submission --- */
function initFormValidation() {
  const form = document.getElementById('contactForm');
  if (!form) return;

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    clearErrors();

    const name = form.querySelector('#name');
    const email = form.querySelector('#email');
    const service = form.querySelector('#service');
    const phone = form.querySelector('#phone');
    let valid = true;

    // Validate Name
    if (!name.value.trim()) {
      showError(name, 'nameError', 'Please enter your full name.');
      valid = false;
    }

    // Validate Email
    if (!email.value.trim()) {
      showError(email, 'emailError', 'Please enter your email address.');
      valid = false;
    } else if (!isValidEmail(email.value)) {
      showError(email, 'emailError', 'Please enter a valid email address.');
      valid = false;
    }

    // Validate Service Selection
    if (!service.value) {
      showError(service, 'serviceError', 'Please select a service package.');
      valid = false;
    }

    // Validate Phone (optional, but if provided check format)
    if (phone.value.trim() && !isValidPhone(phone.value)) {
      showError(phone, 'phoneError', 'Please enter a valid phone number.');
      valid = false;
    }

    if (valid) {
      showSuccess();
    }
  });
}

function showError(input, errorId, message) {
  input.classList.add('form__input--error');
  const errorEl = document.getElementById(errorId);
  if (errorEl) {
    errorEl.textContent = message;
    errorEl.style.display = 'block';
  }
}

function clearErrors() {
  document.querySelectorAll('.form__input--error').forEach(el => {
    el.classList.remove('form__input--error');
  });
  document.querySelectorAll('.form__error').forEach(el => {
    el.textContent = '';
    el.style.display = 'none';
  });
}

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function isValidPhone(phone) {
  const cleaned = phone.replace(/[\s\-\(\)\.]/g, '');
  return /^\+?\d{7,15}$/.test(cleaned);
}

function showSuccess() {
  const form = document.getElementById('contactForm');
  const wrapper = form.closest('.contact__form-wrapper');

  if (wrapper) {
    wrapper.innerHTML = `
      <div class="form__success">
        <div class="form__success-icon">
          <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
            <circle cx="32" cy="32" r="30" stroke="#D4AF37" stroke-width="3" fill="none" opacity="0.3"/>
            <path d="M20 32 L28 40 L44 24" stroke="#D4AF37" stroke-width="3" fill="none"
                  stroke-linecap="round" stroke-linejoin="round"
                  style="stroke-dasharray: 40; stroke-dashoffset: 40; animation: check-draw 0.6s 0.3s ease forwards;"/>
          </svg>
        </div>
        <h3>Message Sent!</h3>
        <p>Thank you for reaching out. We'll be in touch within 24 hours with a custom strategy for your business.</p>
      </div>
    `;
  }
}
