'use strict';
const root=document.documentElement;
const appearance=document.querySelector('#appearance');
appearance.value=root.dataset.mode||'system';
appearance.addEventListener('change',()=>{root.dataset.mode=appearance.value;try{localStorage.setItem('portfolio-appearance',appearance.value);}catch{}});
const menu=document.querySelector('.menu-toggle');const nav=document.querySelector('#nav');
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!open));nav.classList.toggle('open',!open);});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.getAttribute('aria-expanded')==='true'){menu.setAttribute('aria-expanded','false');nav.classList.remove('open');menu.focus();}});
const filters=document.querySelector('[data-filters]');
if(filters){const cards=[...document.querySelectorAll('[data-item]')],search=filters.querySelector('[data-search]'),selects=[...filters.querySelectorAll('[data-filter]')];
 const update=()=>{let visible=0;const q=search.value.toLowerCase().trim();for(const card of cards){const matches=card.textContent.toLowerCase().includes(q)&&selects.every(s=>!s.value||(card.dataset[s.dataset.filter]||'').split('|').includes(s.value))&&(!card.dataset.end||Date.parse(card.dataset.end)>Date.now());card.hidden=!matches;if(matches)visible++;}filters.querySelector('[data-count]').textContent=`${visible} ${visible===1?'result':'results'}`;const empty=document.querySelector('[data-no-results]');if(empty)empty.hidden=visible!==0;};
 search.addEventListener('input',update);selects.forEach(s=>s.addEventListener('change',update));filters.querySelector('[data-reset]').addEventListener('click',()=>{search.value='';selects.forEach(s=>s.value='');update();});update();}
