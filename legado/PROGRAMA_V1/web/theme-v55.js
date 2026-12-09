/* ASTRAL: central theme state and accessible color spheres. */
(()=>{'use strict';
const key='astral-tema-v32';
// background, panel, accent, secondary accent, text, muted text, border, status OK, status error, scheme
const palettes={
 'Observatório':['#0b0a22','#191331','#fde68a','#c4a5f5','#ece8f6','#c1b8dc','#7d6b47','#9ce5b1','#ffa7b6','dark'],
 'Branco e ouro':['#fcfaf5','#ffffff','#78530b','#8b5e16','#28231a','#645b4b','#b89b5b','#17663d','#a4213a','light'],
 'Neon':['#070b19','#10182c','#58f5ef','#ff80ec','#f1f5ff','#bec9ea','#54668d','#72efaa','#ff95ae','dark'],
 'Nebulosa':['#170923','#391b57','#edb4ff','#baadff','#fff1ff','#e0c5ef','#9272a5','#a5edc0','#ffa7b6','dark'],
 'Solar':['#25140a','#42251a','#f4bc57','#ffcda6','#fff0d4','#e9cdb8','#9d7946','#a5edc0','#ffa7b6','dark'],
 'Lunar':['#111a28','#25364a','#c5e1ed','#aebeff','#e6f3fa','#c0d1e1','#748b9e','#a5edc0','#ffa7b6','dark'],
 'Hermético':['#33281c','#4b3927','#ffe2a3','#f4bfb0','#fff2dc','#ead6ba','#a58b5c','#a5edc0','#ffa7b6','dark'],
 'Esmeralda':['#081c19','#153a31','#b8dca6','#86e1d4','#e7ffed','#b8d6c9','#619986','#a5edc0','#ffa7b6','dark'],
 'Abismo':['#08090f','#181b29','#a9b4ff','#ccd2fc','#f1f1ff','#c2c5df','#6e7599','#a5edc0','#ffa7b6','dark'],
 'Rubi':['#240a14','#431827','#ffc0cb','#f5c2a0','#fff1f4','#e4bec9','#9e677b','#a5edc0','#ffa7b6','dark']
};
const names=Object.keys(palettes); const valid=name=>Object.prototype.hasOwnProperty.call(palettes,name);
const header=document.querySelector('header'), tools=header?.querySelector('.tools');if(!tools)return;
const group=document.createElement('div'); group.className='astral-theme-spheres'; group.setAttribute('role','group');group.setAttribute('aria-label','Paletas de cores do ASTRAL');
const select=document.createElement('select');select.className='astral-theme-select';select.setAttribute('aria-label','Tema visual');
const buttons=new Map();let active='Observatório';
for(const name of names){const [bg,,accent,secondary,,,,,,scheme]=palettes[name];const button=document.createElement('button');button.type='button';button.className='astral-theme-sphere';button.setAttribute('aria-label',name);button.setAttribute('aria-pressed','false');button.title=name;button.dataset.theme=name;button.style.setProperty('--sphere-base',bg);button.style.setProperty('--sphere-accent',accent);button.style.setProperty('--sphere-secondary',secondary);const dot=document.createElement('span');dot.setAttribute('aria-hidden','true');button.append(dot);group.append(button);buttons.set(name,button);button.addEventListener('click',()=>apply(name));const opt=document.createElement('option');opt.value=name;opt.textContent=name;select.append(opt);}
header.insertBefore(group,tools);tools.append(select);
function apply(name,persist=true){if(!valid(name))name='Observatório';active=name;const [bg,panel,accent,secondary,text,muted,border,ok,error,scheme]=palettes[name];const root=document.documentElement;root.dataset.astralTheme=name;root.style.colorScheme=scheme;const map={'--fundo':bg,'--caixa':panel,'--ouro':accent,'--ouro2':accent,'--a':accent,'--lilas':secondary,'--texto':text,'--suave':muted,'--borda':border,'--ok':ok,'--erro':error,'--theme-ink':scheme==='light'?'#fffdf5':bg,'--theme-hover':accent+'20','--theme-subtle':accent+'12','--theme-overlay':scheme==='light'?'#fcfaf5ed':'#070817ed'};for(const [k,v] of Object.entries(map))root.style.setProperty(k,v);document.querySelector('meta[name="theme-color"]')?.setAttribute('content',bg);for(const [n,b] of buttons)b.setAttribute('aria-pressed',String(n===name));select.value=name;if(persist)try{localStorage.setItem(key,name)}catch{};}
select.addEventListener('change',()=>apply(select.value));
group.addEventListener('keydown',e=>{const name=e.target?.dataset?.theme;if(!valid(name))return;const i=names.indexOf(name);let next;if(e.key==='ArrowRight'||e.key==='ArrowDown')next=(i+1)%names.length;else if(e.key==='ArrowLeft'||e.key==='ArrowUp')next=(i+names.length-1)%names.length;else if(e.key==='Home')next=0;else if(e.key==='End')next=names.length-1;else return;e.preventDefault();buttons.get(names[next]).focus();});
let stored;try{stored=localStorage.getItem(key)}catch{}apply(stored,false);
window.ASTRAL_THEMES=Object.freeze({names:Object.freeze(names.slice()),valid,apply,get active(){return active}});
window.addEventListener('storage',e=>{if(e.key===key||e.key===null)apply(e.newValue,false)});
})();
