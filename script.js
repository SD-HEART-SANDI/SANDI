// Mobile menu
const nav = document.querySelector('.nav');
const menu = nav.querySelector('button');
const setMenu = open => { nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', open); };
menu.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));

// Slideshows
document.querySelectorAll('.slides').forEach(show => {
  const track = show.querySelector('.track');
  const count = track.children.length;
  const current = () => Math.round(track.scrollLeft / track.clientWidth);
  const go = i => {
    track.querySelectorAll('video').forEach(v => v.pause());
    track.scrollTo({ left: ((i + count) % count) * track.clientWidth, behavior: 'smooth' });
  };
  show.querySelector('.prev').addEventListener('click', () => go(current() - 1));
  show.querySelector('.next').addEventListener('click', () => go(current() + 1));
  const dots = [...track.children].map((_, i) => {
    const dot = document.createElement('button');
    dot.type = 'button';
    dot.setAttribute('aria-label', 'Slide ' + (i + 1));
    dot.addEventListener('click', () => go(i));
    show.querySelector('.dots').append(dot);
    return dot;
  });
  const mark = () => dots.forEach((d, i) => d.setAttribute('aria-current', i === current()));
  track.addEventListener('scroll', mark);
  mark();
});

// Contact form: stays off until the form has an address to send to
const form = document.querySelector('form');
if (form && form.getAttribute('action')) {
  form.querySelector('button').disabled = false;
  form.querySelector('.note').remove();
}
