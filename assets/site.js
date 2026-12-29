(() => {
  const menu = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.nav-links');
  if (menu && nav) {
    const set = open => {menu.setAttribute('aria-expanded', String(open)); nav.classList.toggle('open', open);};
    menu.addEventListener('click', () => set(menu.getAttribute('aria-expanded') !== 'true'));
    nav.addEventListener('click', event => { if (event.target.closest('a')) set(false); });
    document.addEventListener('keydown', event => {if (event.key === 'Escape') {set(false); menu.focus();}});
  }
  const top = document.querySelector('.backtop');
  if (top) {
    const refresh = () => top.classList.toggle('visible', scrollY > 500);
    addEventListener('scroll', refresh, {passive:true}); refresh();
    top.addEventListener('click', () => window.scrollTo({top:0, behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}));
  }
  const search = document.querySelector('#guide-search'), category = document.querySelector('#guide-category'), cards = [...document.querySelectorAll('[data-guide]')];
  if (search && category && cards.length) {
    const count = document.querySelector('#guide-count'), empty = document.querySelector('#guide-empty');
    const update = () => {
      const query = search.value.trim().toLocaleLowerCase(), cat = category.value;
      let total = 0;
      cards.forEach(card => {
        const show = (!query || card.textContent.toLocaleLowerCase().includes(query)) && (!cat || card.dataset.category === cat);
        card.hidden = !show; if (show) total++;
      });
      count.textContent = total + (total === 1 ? ' guide found' : ' guides found');
      empty.hidden = total !== 0;
    };
    search.addEventListener('input', update); category.addEventListener('change', update);
    document.querySelector('#clear-filters')?.addEventListener('click', () => { search.value = ''; category.value = ''; update(); search.focus(); });
    update();
  }
  const checks = [...document.querySelectorAll('[data-safety-check]')];
  if (checks.length) {
    const status = document.querySelector('#check-status');
    const update = () => {status.textContent = checks.filter(c=>c.checked).length + ' of ' + checks.length + ' checks reviewed. This is a reminder, not a safety certification.';};
    checks.forEach(c => c.addEventListener('change', update)); update();
  }
  const form = document.querySelector('#report-form');
  if (form) form.addEventListener('submit', event => {
    event.preventDefault();
    const fd = new FormData(form);
    const text = 'Kipas eFootball feedback draft\nTopic: ' + fd.get('topic') + '\nPage: ' + (fd.get('page') || 'Not provided') + '\nDetails:\n' + fd.get('details') + '\n';
    const url = URL.createObjectURL(new Blob([text], {type:'text/plain;charset=utf-8'}));
    const a = document.createElement('a'); a.href = url; a.download = 'kipas-feedback.txt'; a.click();
    setTimeout(()=>URL.revokeObjectURL(url), 2000);
    document.querySelector('#report-status').textContent='Draft saved to your device. It has not been sent.';
  });
})();
