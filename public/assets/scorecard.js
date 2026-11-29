{
// FiveV AI readiness scorecard: 10 questions, scored 0-2, results by dimension,
// optional written read-out request sent through /api/contact.
const Q=[["Strategy", "We have a single, ranked list of AI use cases with named business owners."], ["Strategy", "Every funded AI initiative has a measurable business target, not just a demo."], ["Strategy", "We know which AI ideas we are deliberately not funding, and why."], ["Strategy", "AI priorities are reviewed by the executive team at least quarterly."], ["Enablement", "At least one AI use case is in production and used every week."], ["Enablement", "The data behind our top AI ideas is accessible, trusted and documented."], ["Enablement", "Roles for AI delivery (owner, builder, approver) are clearly defined."], ["Governance", "We keep an inventory of AI tools and agents in use, including vendor AI."], ["Governance", "Higher-risk AI uses need human approval before they act."], ["Governance", "The board receives regular reporting on AI risk and value."]];
const REC={"Strategy": ["Start with the AI Priorities Sprint", "Your biggest gap is choosing. Three weeks to a funded shortlist and a roadmap.", "/services/ai-priorities-sprint"], "Enablement": ["Start with AI Implementation Planning", "You know what you want; getting it into production is the gap. Plan one use case end to end, then pick the right partner to build it.", "/services/ai-implementation-planning"], "Governance": ["Start with AI Governance", "AI is in use faster than it is controlled. Build the inventory, risk tiers and board reporting first.", "/services/ai-governance"]};
const L=["No","Partly","Yes"],A=Q.map(()=>-1);
const qs=document.getElementById('qs');let last='';
qs.innerHTML=Q.map((q,i)=>{const h=q[0]!==last?`<div class="qgrp">${q[0]}</div>`:'';last=q[0];return h+`<div class="qrow"><p>${i+1}. ${q[1]}</p><div class="seg" role="group" aria-label="Answer to question ${i+1}">${L.map((l,v)=>`<button type="button" id="q${i}v${v}" data-i="${i}" data-v="${v}">${l}</button>`).join('')}</div></div>`}).join('');
const dimsOf=()=>["Strategy","Enablement","Governance"].map(d=>{const idx=Q.map((q,i)=>q[0]===d?i:-1).filter(i=>i>=0);const sc=idx.reduce((a,i)=>a+Math.max(A[i],0),0),mx=idx.length*2;return[d,sc,mx,sc/mx]});
const state=()=>{const tot=A.reduce((a,b)=>a+(b<0?0:b),0),done=A.filter(a=>a>=0).length,dims=dimsOf(),low=dims.slice().sort((a,b)=>a[3]-b[3])[0][0];
 const stage=done<10?`${done} of 10 answered`:tot<=7?"Exploring: ideas, few decisions":tot<=14?"Piloting: activity without scale":"Scaling: ready to expand with control";return{tot,done,dims,low,stage}};
const lead=document.getElementById('leadForm');
const T=(n,p)=>window.fvT&&fvT(n,p);let started=false,completed=false;
const render=()=>{document.querySelectorAll('.seg button').forEach(b=>b.setAttribute('aria-pressed',A[+b.dataset.i]===+b.dataset.v));
 const {tot,done,dims,low,stage}=state();
 document.getElementById('tot').innerHTML=`${tot}<small> / 20</small>`;
 document.getElementById('stage').textContent=stage;
 document.getElementById('bars').innerHTML=dims.map(([d,sc,mx,p])=>`<div class="bar${d===low&&done===10?' low':''}"><span>${d}</span><div class="trk"><i style="width:${Math.round(p*100)}%"></i></div><span>${sc}/${mx}</span></div>`).join('');
 const r=REC[low];
 document.getElementById('rec').innerHTML=done===10?`<b>${r[0]}</b>${r[1]} <a href="${r[2]}">See how it works</a>`:'<b>Answer all ten</b>Your weakest area and the right first step appear here.';
 if(done>0&&!started){started=true;T('scorecard_start',{})}
 if(done===10&&!completed){completed=true;T('scorecard_complete',{score:tot,stage:stage.split(':')[0],weakest_area:low,recommended:r[0]})}
 if(lead)lead.hidden=done!==10;};
qs.addEventListener('click',e=>{const b=e.target.closest('button[data-i]');if(!b)return;A[+b.dataset.i]=+b.dataset.v;render()});
document.getElementById('reset').addEventListener('click',()=>{A.fill(-1);completed=false;render()});
document.getElementById('rec').addEventListener('click',e=>{const a=e.target.closest('a');if(a){const {low}=state();T('scorecard_recommendation_click',{weakest_area:low,service:REC[low][0]})}});
render();
const lf=document.getElementById('leadForm');
if(lf)lf.addEventListener('focusin',()=>{if(!lf.dataset.started){lf.dataset.started=1;T('form_start',{form:'scorecard_readout'})}});
if(lf)lf.addEventListener('submit',e=>{e.preventDefault();const out=document.getElementById('leadOut');
 const bad=fvCheck(lf,[['lnm','name'],['lem','work email'],['lco','company']]);if(bad){out.textContent=bad;T('form_error',{form:'scorecard_readout',error:bad.slice(0,100)});return}
 const {tot,dims,low,stage}=state();
 const lines=[`AI readiness scorecard: ${tot}/20 (${stage})`,...dims.map(([d,sc,mx])=>`${d}: ${sc}/${mx}`),`Weakest area: ${low}`,'',...Q.map((q,i)=>`${i+1}. ${q[1]} ${L[A[i]]??'-'}`)];
 const note=lf.querySelector('#lnote').value.trim();if(note)lines.push('',`Note: ${note}`);
 const fd=new FormData(lf);const body={name:fd.get('name'),email:fd.get('email'),company:fd.get('company'),website:fd.get('website'),practice:'AI scorecard',message:lines.join('\n')};
 const btn=lf.querySelector('button[type=submit]');btn.disabled=true;out.textContent='Sending…';
 fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
 .then(r=>r.json().catch(()=>({ok:false})).then(j=>({r,j})))
 .then(({r,j})=>{if(r.ok&&j.ok){const st=state();T('generate_lead',{form:'scorecard_readout',lead_source:'scorecard',score:st.tot,weakest_area:st.low});out.textContent='Thank you. Your written read-out will arrive within one business day.';lf.reset()}else{out.textContent=j.error||'Something went wrong. Please email support@fivev.io.'}})
 .catch(()=>{out.textContent='Something went wrong. Please email support@fivev.io.'}).finally(()=>{btn.disabled=false})});
}
