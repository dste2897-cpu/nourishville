/* Shows Brocci's reminders. It keeps nothing and never touches the page's own requests. */
self.addEventListener('install',()=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('push',e=>{let d={};try{d=e.data.json()}catch(x){}e.waitUntil(self.registration.showNotification(String(d.title||'NourishVille'),{body:String(d.body||''),icon:'/icon.png?'+(d.face||'happy'),badge:'/icon.png',tag:'routine',renotify:true,data:{}}))});
self.addEventListener('notificationclick',e=>{e.notification.close();e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(L=>L.length?L[0].focus():self.clients.openWindow('/')))});
