const tooltips = document.querySelectorAll('[data-tooltip]');

const checkPosition = (el) => {
  const rect = el.getBoundingClientRect();
  const elementCenter = rect.left + rect.width / 2;
  const viewportWidth = window.innerWidth;

  let zone = 'center';

  if (elementCenter < viewportWidth / 3) {
    zone = 'left';
  } else if (elementCenter > (viewportWidth / 3) * 2) {
    zone = 'right';
  }

  el.setAttribute('data-zone', zone);
};

// Aplica a lógica para Mouse e para Touch (Mobile)
tooltips.forEach(el => {
  checkPosition(el);
  el.addEventListener('mouseenter', _ => checkPosition(el));
  el.addEventListener('touchstart', _ => checkPosition(el), {passive: true});
});