(function(){
var ID='G-BFH42K9SWF',K='g2p-consent';
function get(){try{return localStorage.getItem(K)}catch(e){return null}}
function set(v){try{localStorage.setItem(K,v)}catch(e){}}
function load(){
  if(window.__g2pGa)return;window.__g2pGa=true;
  window.dataLayer=window.dataLayer||[];
  window.gtag=function(){dataLayer.push(arguments)};
  gtag('js',new Date());gtag('config',ID);
  var s=document.createElement('script');s.async=true;
  s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);
}
function clearGa(){
  document.cookie.split(';').forEach(function(c){
    var n=c.split('=')[0].trim();
    if(n.indexOf('_ga')===0){
      var d=location.hostname.replace(/^www\./,'');
      document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/;domain=.'+d;
      document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';
    }
  });
}
function banner(){
  if(document.querySelector('.cookie'))return;
  var b=document.createElement('div');b.className='cookie';b.setAttribute('role','dialog');b.setAttribute('aria-label','Cookies');
  b.innerHTML='<p>We use Google Analytics cookies to count visits and see which pages are useful. Nothing is tracked unless you accept. <a href="/about.html#cookies">More about cookies</a></p>'+
    '<div class="cookie-btns"><button type="button" class="btn" data-c="yes">Accept</button><button type="button" class="btn ghost" data-c="no">Decline</button></div>';
  b.addEventListener('click',function(e){
    var v=e.target.getAttribute&&e.target.getAttribute('data-c');if(!v)return;
    var was=get();set(v);b.remove();
    if(v==='yes'){load()}else{clearGa();if(was==='yes')location.reload()}
  });
  document.body.appendChild(b);
}
var c=get();
if(c==='yes'){load()}else if(c!=='no'){banner()}
document.addEventListener('click',function(e){
  var t=e.target.closest&&e.target.closest('[data-cookie-settings]');
  if(t){e.preventDefault();banner()}
});
})();
