const backdrop = document.getElementById('modalBackdrop');
const orderWindow = document.getElementById('orderWindow');
const form = document.getElementById('orderForm');
const toast = document.getElementById('toast');
const fontType = document.getElementById('fontType');
const fontName = document.getElementById('fontName');
const fileInput = document.getElementById('referenceFile');
const fileName = document.getElementById('fileName');

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('show');
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => toast.classList.remove('show'), 2800);
}

function openOrder(font = '') {
  backdrop.classList.add('open');
  backdrop.setAttribute('aria-hidden', 'false');
  orderWindow.classList.remove('minimized', 'maximized');
  if (font) {
    fontName.value = font;
    const categories = {
      'Neue Form': 'Sans-Serif',
      'Maison Serif': 'Serif',
      'Monument': 'Display',
      'Sunday Notes': 'Handwriting'
    };
    fontType.value = categories[font] || '';
  }
  document.body.style.overflow = 'hidden';
  window.setTimeout(() => document.getElementById('customerName').focus(), 150);
}

function closeOrder() {
  backdrop.classList.remove('open');
  backdrop.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';
  orderWindow.classList.remove('minimized', 'maximized');
}

document.querySelectorAll('[data-open-order]').forEach(button => {
  button.addEventListener('click', () => openOrder());
});
document.querySelectorAll('[data-font]').forEach(button => {
  button.addEventListener('click', () => openOrder(button.dataset.font));
});

document.getElementById('closeWindow').addEventListener('click', closeOrder);
document.getElementById('minimizeWindow').addEventListener('click', () => {
  orderWindow.classList.toggle('minimized');
});
document.getElementById('maximizeWindow').addEventListener('click', () => {
  orderWindow.classList.toggle('maximized');
  orderWindow.classList.remove('minimized');
});
document.getElementById('restoreWindow').addEventListener('click', () => {
  orderWindow.classList.remove('minimized');
});
backdrop.addEventListener('click', event => {
  if (event.target === backdrop) closeOrder();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && backdrop.classList.contains('open')) closeOrder();
});

fileInput.addEventListener('change', () => {
  const file = fileInput.files[0];
  if (!file) {
    fileName.textContent = 'Attach a file';
    return;
  }
  const allowed = /\.(pdf|png|jpe?g|zip)$/i.test(file.name);
  if (!allowed || file.size > 10 * 1024 * 1024) {
    showToast('Choose a PDF, PNG, JPG or ZIP under 10 MB.');
    fileInput.value = '';
    fileName.textContent = 'Attach a file';
    return;
  }
  fileName.textContent = file.name;
});

form.addEventListener('submit', event => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  const payload = {
    name: form.elements.name.value.trim(),
    email: form.elements.email.value.trim(),
    fontType: form.elements.fontType.value,
    fontName: form.elements.fontName.value.trim(),
    description: form.elements.description.value.trim(),
    referenceFile: fileInput.files[0]?.name || null
  };
  // FRONTEND DEMO ONLY:
  // Later, send `payload` plus the selected file to your Python backend.
  // Never put private email credentials or API keys in this JavaScript file.
  console.log('Demo inquiry (not sent):', payload);
  showToast('Thank you — the demo inquiry is ready.');
  form.reset();
  fileName.textContent = 'Attach a file';
  window.setTimeout(closeOrder, 1100);
});

document.querySelectorAll('.filter').forEach(button => {
  button.addEventListener('click', () => {
    document.querySelectorAll('.filter').forEach(item => item.classList.remove('active'));
    button.classList.add('active');
    const filter = button.dataset.filter;
    document.querySelectorAll('.font-card').forEach(card => {
      card.classList.toggle('hidden', filter !== 'all' && card.dataset.category !== filter);
    });
  });
});

const menuToggle = document.querySelector('.menu-toggle');
const nav = document.querySelector('.main-nav');
menuToggle.addEventListener('click', () => {
  const expanded = menuToggle.getAttribute('aria-expanded') === 'true';
  menuToggle.setAttribute('aria-expanded', String(!expanded));
  nav.classList.toggle('open');
});
nav.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  nav.classList.remove('open');
  menuToggle.setAttribute('aria-expanded', 'false');
}));

document.getElementById('year').textContent = new Date().getFullYear();
