/* ============================================================
   KRYPT // OS — Landing Page Interactivity
   ============================================================ */

(function () {
  'use strict';

  // --- IntersectionObserver: Scroll Reveal ---
  function initRevealObserver() {
    var reveals = document.querySelectorAll('.reveal');
    if (!reveals.length) return;

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });

    reveals.forEach(function (el) {
      observer.observe(el);
    });
  }

  // --- Smooth Scroll for Nav Links ---
  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
      anchor.addEventListener('click', function (e) {
        var targetId = this.getAttribute('href');
        if (targetId === '#') return;
        var target = document.querySelector(targetId);
        if (target) {
          e.preventDefault();
          target.scrollIntoView({ behavior: 'smooth' });
          // Close mobile menu if open
          var menu = document.querySelector('.nav-menu');
          var toggle = document.querySelector('.nav-toggle');
          if (menu && menu.classList.contains('open')) {
            menu.classList.remove('open');
            toggle.classList.remove('active');
            toggle.setAttribute('aria-expanded', 'false');
          }
        }
      });
    });
  }

  // --- Mobile Nav Toggle ---
  function initMobileNav() {
    var toggle = document.querySelector('.nav-toggle');
    var menu = document.querySelector('.nav-menu');
    if (!toggle || !menu) return;

    toggle.addEventListener('click', function () {
      var isOpen = menu.classList.toggle('open');
      toggle.classList.toggle('active');
      toggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });
  }

  // --- Priority Slider Live Update ---
  function initPrioritySlider() {
    var slider = document.getElementById('priority-slider');
    var display = document.getElementById('priority-value');
    if (!slider || !display) return;

    slider.addEventListener('input', function () {
      display.textContent = this.value;
    });
  }

  // --- Vault Terminal Transaction Simulator ---
  function initVaultTerminal() {
    var executeBtn = document.getElementById('execute-btn');
    var terminalOutput = document.getElementById('terminal-output');
    var assetSelect = document.getElementById('asset-type');
    var prioritySlider = document.getElementById('priority-slider');

    if (!executeBtn || !terminalOutput) return;

    function randomHex(length) {
      var chars = '0123456789abcdef';
      var result = '';
      for (var i = 0; i < length; i++) {
        result += chars[Math.floor(Math.random() * 16)];
      }
      return result;
    }

    function randomInt(min, max) {
      return Math.floor(Math.random() * (max - min + 1)) + min;
    }

    function runSequence() {
      var asset = assetSelect.value;
      var priority = prioritySlider.value;
      var priorityLabels = ['', 'LOW', 'STANDARD', 'ELEVATED', 'HIGH', 'MAXIMUM'];
      var priorityLabel = priorityLabels[priority] || 'STANDARD';

      // Clear terminal and disable button
      terminalOutput.innerHTML = '';
      executeBtn.disabled = true;

      var txHash = '0x' + randomHex(64);
      var blockHeight = randomInt(800000, 999999);
      var nodeCount = randomInt(6, 14);
      var latency = randomInt(12, 85);

      var lines = [
        { text: '> INITIATING TRANSFER PROTOCOL...', cls: '', delay: 0 },
        { text: '> ASSET SELECTED: ' + asset, cls: 'dim', delay: 400 },
        { text: '> PRIORITY LEVEL: ' + priorityLabel + ' [' + priority + '/5]', cls: 'dim', delay: 700 },
        { text: '> SCANNING BIOMETRIC SIGNATURE...', cls: '', delay: 1100 },
        { text: '> IDENTITY CONFIRMED. VAULT ACCESS GRANTED.', cls: '', delay: 1800 },
        { text: '> GENERATING TRANSACTION HASH...', cls: '', delay: 2400 },
        { text: '> TX: ' + txHash, cls: 'dim', delay: 3000 },
        { text: '> BLOCK HEIGHT: #' + blockHeight, cls: 'dim', delay: 3400 },
        { text: '> ROUTING THROUGH ' + nodeCount + ' GHOST NODES...', cls: '', delay: 3900 },
        { text: '> LATENCY: ' + latency + 'ms // ENCRYPTED TUNNEL ACTIVE', cls: 'dim', delay: 4400 },
        { text: '> \u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588 100%', cls: '', delay: 4900 },
        { text: '> [PROTOCOL ENCRYPTED]', cls: 'highlight', delay: 5500 },
        { text: '> [AIR-GAP READY]', cls: 'highlight', delay: 6000 },
        { text: '> TRANSFER COMPLETE. VAULT SEALED.', cls: 'highlight', delay: 6600 },
        { text: '>', cls: '', delay: 7100 },
        { text: '> SYSTEM READY. AWAITING COMMAND...', cls: 'dim', delay: 7400 },
      ];

      lines.forEach(function (line) {
        setTimeout(function () {
          var p = document.createElement('p');
          p.className = 'terminal-line' + (line.cls ? ' ' + line.cls : '');
          p.textContent = line.text;
          terminalOutput.appendChild(p);
          terminalOutput.scrollTop = terminalOutput.scrollHeight;
        }, line.delay);
      });

      var totalDelay = lines[lines.length - 1].delay + 500;
      setTimeout(function () {
        executeBtn.disabled = false;
      }, totalDelay);
    }

    executeBtn.addEventListener('click', runSequence);
  }

  // --- Active Nav Link on Scroll ---
  function initActiveNavTracking() {
    var sections = document.querySelectorAll('section[id]');
    var navLinks = document.querySelectorAll('.nav-link');

    if (!sections.length || !navLinks.length) return;

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          var id = entry.target.getAttribute('id');
          navLinks.forEach(function (link) {
            link.style.color = '';
            if (link.getAttribute('href') === '#' + id) {
              link.style.color = '#CCFF00';
            }
          });
        }
      });
    }, { threshold: 0.3 });

    sections.forEach(function (section) {
      observer.observe(section);
    });
  }

  // --- Initialize All ---
  document.addEventListener('DOMContentLoaded', function () {
    initRevealObserver();
    initSmoothScroll();
    initMobileNav();
    initPrioritySlider();
    initVaultTerminal();
    initActiveNavTracking();
  });

})();
