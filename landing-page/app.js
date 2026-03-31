/**
 * ═══════════════════════════════════════════════════════════════
 * STRIKER LUXURY REAL ESTATE — Application Controller
 * ═══════════════════════════════════════════════════════════════
 */

document.addEventListener('DOMContentLoaded', () => {
  // ─── Initialize 3D Mansion ───────────────────────────────────
  const mansion = new MansionDeconstructor('mansion-canvas');

  // ─── Navbar Scroll Effect ────────────────────────────────────
  const navbar = document.getElementById('navbar');
  let lastScroll = 0;

  window.addEventListener('scroll', () => {
    const currentScroll = window.pageYOffset;

    if (currentScroll > 80) {
      navbar.classList.add('scrolled');
    } else {
      navbar.classList.remove('scrolled');
    }

    lastScroll = currentScroll;
  }, { passive: true });

  // ─── Hamburger Menu Toggle ───────────────────────────────────
  const menuToggle = document.getElementById('menu-toggle');
  const fullscreenMenu = document.getElementById('fullscreen-menu');

  if (menuToggle && fullscreenMenu) {
    menuToggle.addEventListener('click', () => {
      menuToggle.classList.toggle('active');
      fullscreenMenu.classList.toggle('active');
      document.body.style.overflow = fullscreenMenu.classList.contains('active')
        ? 'hidden' : '';
    });

    // Close menu on link click
    fullscreenMenu.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        menuToggle.classList.remove('active');
        fullscreenMenu.classList.remove('active');
        document.body.style.overflow = '';
      });
    });
  }

  // ─── Ambient Particles ──────────────────────────────────────
  const particlesContainer = document.getElementById('hero-particles');
  if (particlesContainer) {
    const createParticle = () => {
      const particle = document.createElement('div');
      particle.className = 'particle';
      particle.style.left = Math.random() * 100 + '%';
      particle.style.bottom = '-10px';
      particle.style.animationDuration = (8 + Math.random() * 12) + 's';
      particle.style.animationDelay = Math.random() * 5 + 's';
      particle.style.width = (1 + Math.random() * 2) + 'px';
      particle.style.height = particle.style.width;
      particlesContainer.appendChild(particle);

      // Clean up after animation
      setTimeout(() => particle.remove(), 20000);
    };

    // Create initial batch
    for (let i = 0; i < 15; i++) {
      setTimeout(createParticle, i * 300);
    }

    // Continuous generation
    setInterval(createParticle, 1500);
  }

  // ─── Scroll-Triggered Animations ─────────────────────────────
  const observerOptions = {
    threshold: 0.15,
    rootMargin: '0px 0px -50px 0px',
  };

  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
        revealObserver.unobserve(entry.target);
      }
    });
  }, observerOptions);

  // Observe property cards and sections
  document.querySelectorAll('.property-card, #experience, #about, #contact').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(30px)';
    el.style.transition = 'opacity 0.8s cubic-bezier(0.16, 1, 0.3, 1), transform 0.8s cubic-bezier(0.16, 1, 0.3, 1)';
    revealObserver.observe(el);
  });

  // ─── Momentum-Based Smooth Scrolling (Desktop) ──────────────
  if (window.matchMedia('(min-width: 1024px)').matches) {
    let scrollY = window.pageYOffset;
    let targetY = scrollY;
    let isScrolling = false;

    window.addEventListener('wheel', (e) => {
      e.preventDefault();
      targetY = Math.max(0, targetY + e.deltaY * 0.8);
      targetY = Math.min(
        document.documentElement.scrollHeight - window.innerHeight,
        targetY
      );

      if (!isScrolling) {
        isScrolling = true;
        smoothScroll();
      }
    }, { passive: false });

    function smoothScroll() {
      scrollY += (targetY - scrollY) * 0.08;

      if (Math.abs(targetY - scrollY) < 0.5) {
        scrollY = targetY;
        isScrolling = false;
      }

      window.scrollTo(0, scrollY);

      if (isScrolling) {
        requestAnimationFrame(smoothScroll);
      }
    }
  }

  // ─── Form Submission Handler ─────────────────────────────────
  const form = document.querySelector('#contact form');
  if (form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      const originalText = btn.textContent;
      btn.textContent = 'Thank You — We\'ll Be In Touch';
      btn.classList.add('opacity-60');
      btn.disabled = true;
      setTimeout(() => {
        btn.textContent = originalText;
        btn.classList.remove('opacity-60');
        btn.disabled = false;
        form.reset();
      }, 3000);
    });
  }

  // ─── Keyboard Navigation ────────────────────────────────────
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      // Close mobile menu
      if (fullscreenMenu && fullscreenMenu.classList.contains('active')) {
        menuToggle.classList.remove('active');
        fullscreenMenu.classList.remove('active');
        document.body.style.overflow = '';
      }
      // Reset 3D camera
      if (mansion && mansion.flyInTarget) {
        mansion.resetCamera();
      }
    }
  });
});
