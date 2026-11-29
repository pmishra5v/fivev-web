{
// Shared behaviour: Services menu, contact form.
const dd=document.querySelector('.dd');
if(dd){dd.addEventListener('click',e=>{if(e.target.closest('.ddm a'))dd.open=false});document.addEventListener('click',e=>{if(!dd.contains(e.target))dd.open=false});document.addEventListener('keydown',e=>{if(e.key==='Escape')dd.open=false})}
const f=document.getElementById('f');
if(f){
 const sel=document.getElementById('pr'),want=new URLSearchParams(location.search).get('service');
 if(want&&sel)[...sel.options].forEach(o=>{if(o.value===want)sel.value=want});
 f.addEventListener('submit',e=>{e.preventDefault();const out=document.getElementById('sent');
 if(!f.checkValidity()){out.textContent='Please fill in your name, work email, company and priority.';return}
 const btn=f.querySelector('button[type=submit]');btn.disabled=true;out.textContent='Sending…';
 fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))})
 .then(r=>r.json().catch(()=>({ok:false})).then(j=>({r,j})))
 .then(({r,j})=>{if(r.ok&&j.ok){out.textContent='Thank you. Your request is in, and you will hear back within one business day.';f.reset()}else{out.textContent=j.error||'Something went wrong. Please email support@fivev.io.'}})
 .catch(()=>{out.textContent='Something went wrong. Please email support@fivev.io.'}).finally(()=>{btn.disabled=false})});
}
}
