const tooltips = document.querySelectorAll('[data-tooltip]');

const checkPosition = (el) => {
  const rect = el.getBoundingClientRect();
  const elementCenter = rect.left + rect.width / 2;
  const viewportWidth = window.innerWidth;

  let zone = 'center';

  if (elementCenter < viewportWidth / 3)
  {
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
document.addEventListener('touchend', handleZhHover, { passive: false });

const isTouchDevice = window.matchMedia('(pointer: coarse)').matches;
let caption = undefined;
let captionLink = undefined;
let captionText = undefined;
if (isTouchDevice)
{
  const elt = document.createElement('caption');
  elt.classList.add('link-data');
  caption = document.body.insertAdjacentElement('beforeend', elt);

  const textNode = document.createElement("p");
  captionText = caption.appendChild(textNode);

  const a = document.createElement('a');
  a.textContent = '>>';
  captionLink = caption.appendChild(a);
}

function handleTooltip(ev)
{
  const a = ev.target.closest('a');
  const tooltip = ev.target.closest('[data-tooltip]');
  if (isTouchDevice && ev.type === 'touchend' && ((a && a.href) || tooltip))
  {
    // prevent the a click on the first time
    ev.preventDefault();

    if (caption)
    {
      caption.classList.add('active');
      if (tooltip)
      {
        captionText.textContent = tooltip.dataset.tooltip;
      } else {
        captionText.textContent = ev.target.textContent;
      }

      if (a)
      {
        captionLink.href = a.href;
        captionLink.style.display = 'block';
      } else {
        captionLink.style.display = 'none';
      }
    }
  } else if (caption && !ev.target.closest('caption.link-data')) {
    caption.classList.remove('active');
  }
}

function handleZhHover(ev)
{
  const el = ev.target.closest('.zh-elt');
  if (!el)
  {
    document.body.classList.remove("has-zh-selected");
    document.querySelectorAll('.zh-selected').forEach(item => {
      item.classList.remove("zh-selected");
    });

    handleTooltip(ev);
    return;
  };

  // find the u-class for this unicode character
  const uClass = [...el.classList].find(cls => cls.startsWith('utf'));
  if (!uClass) return;

  const isExpanded = el.classList.contains('zh-selected');
  if (!isExpanded)
  {
    if (isTouchDevice && ev.type === 'touchend' && el.href)
    {
      handleTooltip(ev);
    } else if (caption && !ev.target.closest('caption.link-data')) {
      caption.classList.remove('active');
    }

    document.querySelectorAll('.zh-selected').forEach(item => {
      item.classList.remove("zh-selected");
    });
  }

  const isEntering = ev.type === 'mouseover' || (ev.type === 'touchend' && !isExpanded);
  const action = isEntering ? 'add' : 'remove';

  // set the action
  document.querySelectorAll(`.${uClass}`).forEach(item => {
    item.classList[action]("zh-selected");
  });

  document.body.classList[action]("has-zh-selected");
}