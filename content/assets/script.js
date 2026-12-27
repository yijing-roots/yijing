const isTouchDevice = window.matchMedia('(pointer: coarse)').matches;

/* ---- tooltips ----
 * One floating box for the whole page (position: fixed, hidden with display: none), so a tooltip never
 * takes layout space and never widens the page. It shows `data-tooltip` (text) or, for `.has-tip`, the
 * html of its `.tip-body` child (which may hold links: the box stays open while the mouse is over it).
 * It is placed above the element, or below when there is no room, and kept inside the viewport.
 */
const tip = document.createElement('div');
tip.className = 'tip';
tip.setAttribute('role', 'tooltip');
document.body.appendChild(tip);

let tipOwner = null;
let hideTimer = undefined;

function tipTarget(node)
{
  return node && node.closest ? node.closest('[data-tooltip], .has-tip') : null;
}

/* in the blank-page mode, the drawing title of a character whose title is a decided sense (see below) */
function isBlank() { return document.documentElement.classList.contains('blank'); }
function tipText(el) { return (isBlank() && el.dataset.drawing) || el.dataset.tooltip; }

function fillTip(el)
{
  const body = el.classList.contains('has-tip') ? el.querySelector('.tip-body') : null;
  if (body)
  {
    tip.innerHTML = body.innerHTML;
    tip.classList.add('rich');
  } else {
    tip.textContent = tipText(el);
    tip.classList.remove('rich');
  }
}

function showTip(el)
{
  clearTimeout(hideTimer);
  if (tipOwner === el) return;
  tipOwner = el;
  fillTip(el);
  tip.style.left = '0px';
  tip.style.top = '0px';
  tip.classList.add('on');

  const r = el.getBoundingClientRect();
  const t = tip.getBoundingClientRect();
  const vw = document.documentElement.clientWidth;
  const vh = window.innerHeight;
  const gap = 6, pad = 8;

  let left = r.left + r.width / 2 - t.width / 2;
  left = Math.max(pad, Math.min(left, vw - t.width - pad));
  let top = r.top - t.height - gap;
  if (top < pad) top = Math.min(r.bottom + gap, vh - t.height - pad);

  tip.style.left = `${Math.round(left)}px`;
  tip.style.top = `${Math.round(Math.max(pad, top))}px`;
}

function hideTip(now)
{
  clearTimeout(hideTimer);
  const go = () => { tip.classList.remove('on'); tipOwner = null; };
  if (now) go(); else hideTimer = setTimeout(go, tip.classList.contains('rich') ? 250 : 0);
}

if (!isTouchDevice)
{
  document.addEventListener('mouseover', ev => {
    if (tip.contains(ev.target)) { clearTimeout(hideTimer); return; }
    const el = tipTarget(ev.target);
    if (el && (el.dataset.tooltip || el.classList.contains('has-tip'))) showTip(el);
    else if (tipOwner) hideTip(false);
  });
  document.addEventListener('focusin', ev => {
    const el = tipTarget(ev.target);
    if (el) showTip(el);
  });
  document.addEventListener('focusout', () => hideTip(false));
  window.addEventListener('scroll', () => hideTip(true), { passive: true });
  window.addEventListener('resize', () => hideTip(true));
}

/* ---- highlighting every occurrence of the same character ---- */
document.addEventListener('mouseover', handleZhHover);
document.addEventListener('mouseout', handleZhHover);
/* a touch that moved is a scroll, not a tap: it selects nothing and opens no tooltip (Cauê, 2026-12-15) */
let touchStart = null;
document.addEventListener('touchstart', ev => {
  const t = ev.touches[0];
  touchStart = t ? { x: t.clientX, y: t.clientY } : null;
}, { passive: true });
function isScroll(ev)
{
  if (ev.type !== 'touchend' || !touchStart) return false;
  const t = ev.changedTouches[0];
  return !!t && Math.hypot(t.clientX - touchStart.x, t.clientY - touchStart.y) > 10;
}
document.addEventListener('touchend', ev => { if (!isScroll(ev)) handleZhHover(ev); }, { passive: false });

/* on touch devices the tooltip goes to a bar at the bottom of the screen, with a link to follow */
let caption = undefined;
let captionLink = undefined;
let captionText = undefined;
if (isTouchDevice)
{
  const elt = document.createElement('div');
  elt.classList.add('link-data');
  caption = document.body.insertAdjacentElement('beforeend', elt);

  const textNode = document.createElement("p");
  captionText = caption.appendChild(textNode);

  const a = document.createElement('a');
  a.textContent = '>>';
  captionLink = caption.appendChild(a);
}

/*
 * On a phone, a tap on something whose tooltip is the point (a glossed character, ※, an IDS mark, a label
 * with an explanation) shows the tooltip in the bar at the bottom. A Chinese character with a page shows its
 * tooltip too, with » to open the page (the tooltip says what the character is, which is what one wants
 * while reading). A source's alias (fu, dh, mw…) shows what the source is, with » to open its page (Cauê,
 * 2026-12-15). Every other link (navigation, lines of the figure…) simply opens on tap.
 */
function interceptsTap(ev)
{
  const a = ev.target.closest('a');
  const tooltip = tipTarget(ev.target);
  if (!tooltip) return false;
  if (!a || !a.href) return true;
  return !!ev.target.closest('.zh-elt, cite[data-tooltip]');
}

function handleTooltip(ev)
{
  const a = ev.target.closest('a');
  const tooltip = tipTarget(ev.target);
  if (isTouchDevice && ev.type === 'touchend' && !ev.target.closest('.link-data') && interceptsTap(ev))
  {
    // prevent the a click on the first time
    ev.preventDefault();

    if (caption)
    {
      caption.classList.add('active');
      const body = tooltip && tooltip.classList.contains('has-tip') ? tooltip.querySelector('.tip-body') : null;
      if (body)
      {
        captionText.innerHTML = body.innerHTML;
      } else if (tooltip && tooltip.dataset.tooltip) {
        captionText.textContent = tipText(tooltip);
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
  } else if (caption && !ev.target.closest('.link-data')) {
    caption.classList.remove('active');
  }
}

function handleZhHover(ev)
{
  // a word with a page (幽人) is one element: its characters inside are marked with it
  const el = ev.target.closest('.zh-word') || ev.target.closest('.zh-elt');
  if (!el)
  {
    document.body.classList.remove("has-zh-selected");
    document.querySelectorAll('.zh-selected').forEach(item => {
      item.classList.remove("zh-selected");
    });

    handleTooltip(ev);
    return;
  };

  // find the u-class for this unicode character (utfN), or for this word (zhw-N-M)
  const uClass = [...el.classList].find(cls => cls.startsWith('utf') || cls.startsWith('zhw-'));
  if (!uClass)
  {
    if (ev.type === 'touchend') handleTooltip(ev);
    return;
  }

  const isExpanded = el.classList.contains('zh-selected');
  if (!isExpanded)
  {
    if (isTouchDevice && ev.type === 'touchend' && el.dataset.tooltip)
    {
      handleTooltip(ev);
    } else if (caption && !ev.target.closest('.link-data')) {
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

/* ---- folds that remember ----
 * A fold (`details[data-fold]`: "manuscripts", "interpretation") that the reader left open stays open on the next
 * pages, and closed once closed again (Cauê, 2026-12-15). Kept in localStorage, one key per kind of fold.
 */
document.querySelectorAll('details[data-fold]').forEach(d => {
  const key = 'fold:' + d.dataset.fold;
  try { if (localStorage.getItem(key) === 'open') d.open = true; } catch (e) {}
  d.addEventListener('toggle', () => {
    try { if (d.open) localStorage.setItem(key, 'open'); else localStorage.removeItem(key); } catch (e) {}
  });
});

/* ---- the blank-page mode ----
 * A setting (the page Configurações / Settings) that hides our translations and our interpretations of the lines,
 * and shows the characters whose title is a sense we have decided by their drawing alone, so that the reader makes
 * their own reading (Cauê, 2026-12-19; generator view/blank.rs). The class `blank` on <html> is set before paint by
 * a script in the head; the css hides `.ours` and swaps `.t-ours` / `.t-drawing`; here, the titles (`title`, the
 * page's <title>) take their `data-drawing`. Turning it on asks first; turning it off does not.
 */
function applyBlankTitles()
{
  document.querySelectorAll('[data-drawing]').forEach(el => {
    if (el.tagName === 'TITLE') document.title = el.dataset.drawing;
    else if (el.hasAttribute('title')) el.setAttribute('title', el.dataset.drawing);
  });
}
function setBlank(on)
{
  try { if (on) localStorage.setItem('blank', 'on'); else localStorage.removeItem('blank'); } catch (e) {}
  if (on) { document.documentElement.classList.add('blank'); applyBlankTitles(); }
  else location.reload();
}
if (isBlank()) applyBlankTitles();
document.querySelectorAll('[data-blank-off]').forEach(a => a.addEventListener('click', ev => { ev.preventDefault(); setBlank(false); }));
const blankSwitch = document.getElementById('blank-mode');
if (blankSwitch)
{
  blankSwitch.checked = isBlank();
  blankSwitch.addEventListener('change', () => {
    if (!blankSwitch.checked) { setBlank(false); return; }
    if (window.confirm(blankSwitch.dataset.confirm)) setBlank(true);
    else blankSwitch.checked = false;
  });
}
