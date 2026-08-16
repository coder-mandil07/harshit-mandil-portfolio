/**
 * HTML5 Semantic & Accessible Portfolio - Vanilla JavaScript
 * Progressive enhancement interactions: Accessible Nav, Project Filter, Form Feedback
 */

document.addEventListener('DOMContentLoaded', () => {
  initMobileNav();
  initProjectFilter();
  initContactForm();
  updateCopyrightYear();
});

/**
 * 1. Accessible Mobile Navigation Drawer
 */
function initMobileNav() {
  const navToggle = document.getElementById('nav-toggle');
  const navList = document.getElementById('nav-list');

  if (!navToggle || !navList) return;

  function closeMenu() {
    navToggle.setAttribute('aria-expanded', 'false');
    navList.classList.remove('is-open');
    navToggle.focus();
  }

  function openMenu() {
    navToggle.setAttribute('aria-expanded', 'true');
    navList.classList.add('is-open');
  }

  navToggle.addEventListener('click', () => {
    const isExpanded = navToggle.getAttribute('aria-expanded') === 'true';
    if (isExpanded) {
      closeMenu();
    } else {
      openMenu();
    }
  });

  // Close when pressing Escape key
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && navToggle.getAttribute('aria-expanded') === 'true') {
      closeMenu();
    }
  });

  // Close when clicking outside
  document.addEventListener('click', (event) => {
    if (!navToggle.contains(event.target) && !navList.contains(event.target)) {
      if (navToggle.getAttribute('aria-expanded') === 'true') {
        navToggle.setAttribute('aria-expanded', 'false');
        navList.classList.remove('is-open');
      }
    }
  });

  // Reset menu if window is resized past mobile breakpoint
  window.addEventListener('resize', () => {
    if (window.innerWidth >= 768) {
      navToggle.setAttribute('aria-expanded', 'false');
      navList.classList.remove('is-open');
    }
  });
}

/**
 * 2. Progressive Enhancement: Project Filter
 */
function initProjectFilter() {
  const filterButtons = document.querySelectorAll('.filter-btn');
  const projectCards = document.querySelectorAll('.project-card');
  const liveStatus = document.getElementById('filter-status');

  if (!filterButtons.length || !projectCards.length) return;

  filterButtons.forEach(button => {
    button.addEventListener('click', () => {
      const category = button.getAttribute('data-filter');

      // Update button active state
      filterButtons.forEach(btn => btn.setAttribute('aria-pressed', 'false'));
      button.setAttribute('aria-pressed', 'true');

      let visibleCount = 0;

      // Filter project cards
      projectCards.forEach(card => {
        const cardCategory = card.getAttribute('data-category');
        if (category === 'all' || cardCategory === category) {
          card.style.display = 'flex';
          visibleCount++;
        } else {
          card.style.display = 'none';
        }
      });

      // Announce filter change to screen readers
      if (liveStatus) {
        const categoryName = button.textContent.trim();
        liveStatus.textContent = `Showing ${visibleCount} project${visibleCount === 1 ? '' : 's'} for filter: ${categoryName}`;
      }
    });
  });
}

/**
 * 3. Accessible Contact Form Validation & Submission
 */
function initContactForm() {
  const contactForm = document.getElementById('contact-form');
  const formStatus = document.getElementById('form-status');

  if (!contactForm || !formStatus) return;

  const fields = [
    { id: 'user-name', errorId: 'name-error', validate: val => val.trim().length >= 2, message: 'Please enter your full name (minimum 2 characters).' },
    { id: 'user-email', errorId: 'email-error', validate: val => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val.trim()), message: 'Please enter a valid email address (e.g. name@domain.com).' },
    { id: 'user-subject', errorId: 'subject-error', validate: val => val.trim().length >= 3, message: 'Please enter a subject (minimum 3 characters).' },
    { id: 'user-message', errorId: 'message-error', validate: val => val.trim().length >= 10, message: 'Please enter a message with at least 10 characters.' }
  ];

  // Helper to validate single field
  function validateField(fieldConfig) {
    const input = document.getElementById(fieldConfig.id);
    const errorElem = document.getElementById(fieldConfig.errorId);
    if (!input || !errorElem) return true;

    const isValid = fieldConfig.validate(input.value);
    if (!isValid) {
      input.setAttribute('aria-invalid', 'true');
      errorElem.textContent = fieldConfig.message;
      errorElem.classList.add('is-visible');
    } else {
      input.setAttribute('aria-invalid', 'false');
      errorElem.textContent = '';
      errorElem.classList.remove('is-visible');
    }
    return isValid;
  }

  // Real-time blur validation
  fields.forEach(fieldConfig => {
    const input = document.getElementById(fieldConfig.id);
    if (input) {
      input.addEventListener('blur', () => {
        // Only validate on blur if field has value or was touched
        if (input.value.trim().length > 0) {
          validateField(fieldConfig);
        }
      });

      input.addEventListener('input', () => {
        // If it was already invalid, clear error as user fixes it
        if (input.getAttribute('aria-invalid') === 'true') {
          validateField(fieldConfig);
        }
      });
    }
  });

  contactForm.addEventListener('submit', (event) => {
    event.preventDefault();

    let allValid = true;
    let firstInvalidInput = null;

    fields.forEach(fieldConfig => {
      const isValid = validateField(fieldConfig);
      if (!isValid) {
        allValid = false;
        if (!firstInvalidInput) {
          firstInvalidInput = document.getElementById(fieldConfig.id);
        }
      }
    });

    if (!allValid) {
      formStatus.className = 'form-status-alert is-error';
      formStatus.textContent = 'Please fix the errors indicated below before submitting.';
      if (firstInvalidInput) {
        firstInvalidInput.focus();
      }
      return;
    }

    // Success Simulation
    formStatus.className = 'form-status-alert is-success';
    formStatus.textContent = 'Thank you! Your message has been received. I will get back to you within 24–48 hours.';
    
    // Reset inputs
    contactForm.reset();
    fields.forEach(fieldConfig => {
      const input = document.getElementById(fieldConfig.id);
      if (input) {
        input.removeAttribute('aria-invalid');
      }
    });

    // Move focus to the status confirmation message
    formStatus.setAttribute('tabindex', '-1');
    formStatus.focus();
  });
}

/**
 * 4. Auto-update footer copyright year
 */
function updateCopyrightYear() {
  const yearElement = document.getElementById('current-year');
  if (yearElement) {
    yearElement.textContent = new Date().getFullYear();
  }
}
