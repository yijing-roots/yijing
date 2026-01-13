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

tooltips.forEach(el => {
  checkPosition(el);
  el.addEventListener('mouseenter', _ => checkPosition(el));
  el.addEventListener('touchstart', _ => checkPosition(el), {passive: true});
});

document.addEventListener('mouseover', handleZhHover);
document.addEventListener('mouseout', handleZhHover);
document.addEventListener('touchstart', handleZhHover);

function handleZhHover(ev)
{
  const el = ev.target.closest('.zh-elt');
  if (!el)
    {
    document.body.classList.remove("has-zh-selected");
    return;
  };

  // find the u-class for this unicode character
  const uClass = [...el.classList].find(cls => cls.startsWith('u'));
  if (!uClass) return;

  const isEntering = ev.type === 'mouseover';
  const action = isEntering ? 'add' : 'remove';

  // set the action
  document.querySelectorAll(`.${uClass}`).forEach(item => {
    item.classList[action]("zh-selected");
  });

  document.body.classList[action]("has-zh-selected");
}