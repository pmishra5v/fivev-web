{
// Shared behaviour: Services menu, contact form.
// Form checks shared with the scorecard: name the first problem and move the cursor there.
const FREE_MAIL=new Set(["gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.uk", "yahoo.co.in", "ymail.com", "rocketmail.com", "hotmail.com", "hotmail.co.uk", "outlook.com", "live.com", "msn.com", "icloud.com", "me.com", "mac.com", "aol.com", "proton.me", "protonmail.com", "pm.me", "gmx.com", "gmx.net", "gmx.de", "mail.com", "yandex.com", "yandex.ru", "zoho.com", "zohomail.com", "rediffmail.com", "qq.com", "163.com", "126.com", "tutanota.com", "tuta.io", "hey.com", "fastmail.com", "inbox.com", "web.de", "libero.it", "free.fr", "orange.fr", "btinternet.com", "comcast.net", "verizon.net", "att.net", "sbcglobal.net", "cox.net", "mailinator.com", "guerrillamail.com", "10minutemail.com", "temp-mail.org", "yopmail.com"]);
window.fvCheck=(form,fields)=>{for(const [id,label] of fields){const el=form.querySelector("#"+id);const v=(el.value||"").trim();if(!v){el.focus();return "Please add your "+label+"."}if(el.type==="email"){if(!el.checkValidity()||!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)){el.focus();return "Please enter a valid work email."}if(FREE_MAIL.has(v.split("@").pop().toLowerCase())){el.focus();return "Please use your work email address. Personal addresses such as Gmail, Yahoo or Outlook.com are not accepted."}}}return ""};
const dd=document.querySelector('.dd');
if(dd){dd.addEventListener('click',e=>{if(e.target.closest('.ddm a'))dd.open=false});document.addEventListener('click',e=>{if(!dd.contains(e.target))dd.open=false});document.addEventListener('keydown',e=>{if(e.key==='Escape')dd.open=false})}
const f=document.getElementById('f');
if(f){
 const sel=document.getElementById('pr'),want=new URLSearchParams(location.search).get('service');
 if(want&&sel)[...sel.options].forEach(o=>{if(o.value===want)sel.value=want});
 f.addEventListener('submit',e=>{e.preventDefault();const out=document.getElementById('sent');
 const bad=fvCheck(f,[['nm','name'],['em','work email'],['co','company']]);if(bad){out.textContent=bad;return}
 const btn=f.querySelector('button[type=submit]');btn.disabled=true;out.textContent='Sending…';
 fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))})
 .then(r=>r.json().catch(()=>({ok:false})).then(j=>({r,j})))
 .then(({r,j})=>{if(r.ok&&j.ok){out.textContent='Thank you. Your request is in, and you will hear back within one business day.';f.reset()}else{out.textContent=j.error||'Something went wrong. Please email support@fivev.io.'}})
 .catch(()=>{out.textContent='Something went wrong. Please email support@fivev.io.'}).finally(()=>{btn.disabled=false})});
}
}
