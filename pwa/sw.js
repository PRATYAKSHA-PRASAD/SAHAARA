self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
 if(e.request.mode==='navigate' && e.request.method==='GET' && new URL(e.request.url).origin===location.origin)
   e.respondWith(fetch(e.request).catch(()=>new Response(OFFLINE_PAGE,{headers:{'Content-Type':'text/html; charset=utf-8'}})));
});
