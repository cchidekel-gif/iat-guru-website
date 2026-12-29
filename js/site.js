/* Integration & Test Guru: cookie consent, analytics and form helpers. */
(function(){
  var meta=function(n){var m=document.querySelector('meta[name="'+n+'"]');return m?m.content:"";};
  var GA=meta("gs-ga-id"), KEY="gs-cookie-choice";
  function loadGA(){
    if(!GA||window.__gsGA)return; window.__gsGA=1;
    var s=document.createElement("script");s.async=1;s.src="https://www.googletagmanager.com/gtag/js?id="+GA;document.head.appendChild(s);
    window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments);};
    gtag("js",new Date());gtag("config",GA);
  }
  function banner(){
    var b=document.getElementById("gs-cookie"); if(!b)return;
    var c=null; try{c=localStorage.getItem(KEY);}catch(e){}
    if(c==="accept"){loadGA();return;} if(c==="decline")return;
    if(!GA)return; /* no analytics configured yet, so no banner */
    b.style.display="block";
    b.querySelector(".gs-accept").onclick=function(){try{localStorage.setItem(KEY,"accept");}catch(e){}b.style.display="none";loadGA();};
    b.querySelector(".gs-decline").onclick=function(){try{localStorage.setItem(KEY,"decline");}catch(e){}b.style.display="none";};
  }
  function forms(){
    document.querySelectorAll("form[data-gs-pending]").forEach(function(f){
      f.addEventListener("submit",function(e){e.preventDefault();alert("This form isn't connected yet. It will work once the site goes live.");});
    });
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",function(){banner();forms();});else{banner();forms();}
})();
