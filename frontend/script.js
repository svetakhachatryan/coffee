// ============================================
// Menu filter buttons (visual toggle only)
// ============================================
const filterButtons = document.querySelectorAll('.filter-btn');
filterButtons.forEach((btn) => {
  btn.addEventListener('click', () => {
    filterButtons.forEach((b) => b.classList.remove('filter-btn--active'));
    btn.classList.add('filter-btn--active');
  });
});

// ============================================
// Newsletter form submit (front-end only demo)
// ============================================
const newsletterForm = document.getElementById('newsletter-form');
if (newsletterForm) {
  newsletterForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const email = document.getElementById('newsletter-email').value;
    alert(`Thank you for subscribing, ${email}!`);
    newsletterForm.reset();
  });
}

// ============================================
// Contact form submit (front-end only demo)
// ============================================
const contactForm = document.getElementById('contact-form');
if (contactForm) {
  contactForm.addEventListener('submit', (e) => {
    e.preventDefault();
    alert('Your message has been sent. We will get back to you soon!');
    contactForm.reset();
  });
}