const C='wab-v24';const A=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','img/hero.jpg','img/ot.jpg','img/nt.jpg','img/olive.jpg','fonts/playfair-display-latin-wght-normal.woff2','fonts/playfair-display-latin-wght-italic.woff2','fonts/newsreader-latin-wght-normal.woff2','fonts/newsreader-latin-wght-italic.woff2','fonts/hanken-grotesk-latin-wght-normal.woff2',];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(A)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET')return;const u=new URL(q.url);if(u.origin!==location.origin)return;
const page=q.mode==='navigate'||u.pathname.endsWith('/')||/\/(index\.html|manifest\.webmanifest|sw\.js)$/.test(u.pathname);
if(page){e.respondWith(new Promise(res=>{let done=false;const cached=()=>caches.match(q).then(r=>r||caches.match('index.html'));
const t=setTimeout(()=>{if(!done)cached().then(r=>{if(r&&!done){done=true;res(r)}})},4000);
fetch(q,{cache:'no-cache'}).then(n=>{if(n&&n.ok){const c=n.clone();caches.open(C).then(x=>x.put(q,c));done=true;clearTimeout(t);res(n)}else throw 0}).catch(()=>{clearTimeout(t);if(!done){done=true;cached().then(res)}})}));return}
e.respondWith(caches.match(q).then(r=>r||fetch(q).then(n=>{if(n&&n.ok){const c=n.clone();caches.open(C).then(x=>x.put(q,c))}return n}).catch(()=>caches.match('index.html'))))});
