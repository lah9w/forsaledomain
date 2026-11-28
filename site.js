(function(){
var ID='G-BFH42K9SWF',K='g2p-consent';
function get(){try{return localStorage.getItem(K)}catch(e){return null}}
function set(v){try{localStorage.setItem(K,v)}catch(e){}}
function load(){
  if(window.__g2pGa)return;window.__g2pGa=true;
  window['ga-disable-'+ID]=false;
  window.dataLayer=window.dataLayer||[];
  window.gtag=function(){dataLayer.push(arguments)};
  gtag('js',new Date());
  gtag('config',ID,{allow_google_signals:false,allow_ad_personalization_signals:false});
  var s=document.createElement('script');s.async=true;
  s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);
}
function stop(){
  window['ga-disable-'+ID]=true;
  document.cookie.split(';').forEach(function(c){
    var n=c.split('=')[0].trim();
    if(n.indexOf('_ga')===0){
      var d=location.hostname.replace(/^www\./,'');
      document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/;domain=.'+d;
      document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';
    }
  });
}
function notice(){
  var old=document.querySelector('.cookie');if(old)old.remove();
  var off=get()==='no';
  var b=document.createElement('div');b.className='cookie';b.setAttribute('role','status');
  b.innerHTML='<p>'+(off?'Analytics is off for you on this site.':'We use a cookie to see which pages people find useful. Is that OK?')+' <a href="/about.html#cookies">More about cookies</a></p>'+
    '<div class="cookie-btns">'+(off?'<button type="button" data-c="on">Turn on</button>':'<button type="button" data-c="no">No thanks</button>')+
    '<button type="button" data-c="close">'+(off?'Close':'That\'s fine')+'</button></div>';
  b.addEventListener('click',function(e){
    var v=e.target.getAttribute&&e.target.getAttribute('data-c');if(!v)return;
    if(v==='no'){set('no');stop()}
    else if(v==='on'){set('ok');load()}
    else if(get()!=='no'){set('ok')}
    b.remove();
  });
  document.body.appendChild(b);
}
var c=get();
if(c==='no'){window['ga-disable-'+ID]=true}else{load();if(c!=='ok'&&c!=='yes'){notice()}}
document.addEventListener('click',function(e){
  var t=e.target.closest&&e.target.closest('[data-cookie-settings]');
  if(t){e.preventDefault();notice()}
});
})();
