const API_BASE = window.CARDX_API_BASE || "http://127.0.0.1:8081";
async function refreshDashboard() {
  const apiStatus=document.getElementById("api-status"), cardList=document.getElementById("card-list"), jobList=document.getElementById("job-list");
  try {
    const [h,c,j]=await Promise.all([fetch(API_BASE+"/api/health"),fetch(API_BASE+"/api/cards"),fetch(API_BASE+"/api/imports")]);
    if(!h.ok||!c.ok||!j.ok) throw new Error("API request failed");
    const health=await h.json(), cards=await c.json(), jobs=await j.json();
    apiStatus.textContent=health.import_engine?"API online · importer ready":"API online · storage not configured";
    renderCards(cards,cardList); renderJobs(jobs,jobList);
  } catch { apiStatus.textContent="API offline"; }
}
function renderCards(cards,container) {
  if(!cards.length){container.className="empty-state";container.innerHTML='<div class="empty-icon">＋</div><strong>No SD card detected</strong><p>Insert a card that is mounted below the configured media root. Import always requires your approval.</p>';return;}
  container.className="card-list";container.replaceChildren();
  cards.forEach(card=>{
    const row=document.createElement("div");row.className="job-row";
    const details=document.createElement("div"),name=document.createElement("strong"),meta=document.createElement("div");
    name.textContent=card.label;meta.className="muted-text";meta.textContent=card.device_id+" · "+formatBytes(card.capacity_bytes);details.append(name,meta);
    const button=document.createElement("button");button.textContent="Approve import";button.addEventListener("click",()=>approveCard(card.device_id,button));
    row.append(details,button);container.append(row);
  });
}
async function approveCard(deviceId,button){
  if(!confirm("Start copying this SD card to local storage and verify every file with SHA-256? The SD card will not be changed."))return;
  button.disabled=true;button.textContent="Importing…";
  try{
    const response=await fetch(API_BASE+"/api/imports/approve/"+encodeURIComponent(deviceId),{method:"POST"});
    const payload=await response.json();if(!response.ok)throw new Error(payload.detail||payload.message||"Import failed");
    alert(payload.state==="local_complete"?"Import and SHA-256 verification completed.\n"+payload.file_count+" files copied to:\n"+payload.destination:payload.message);
    await refreshDashboard();
  }catch(error){alert(error.message);button.disabled=false;button.textContent="Approve import";}
}
function renderJobs(jobs,container){
  document.getElementById("active-count").textContent=String(jobs.filter(j=>["awaiting_approval","copying","verifying"].includes(j.state)).length);
  container.replaceChildren();if(!jobs.length){const p=document.createElement("p");p.className="muted-text";p.textContent="No import jobs yet.";container.append(p);return;}
  jobs.slice(0,8).forEach(job=>{
    const row=document.createElement("div");row.className="job-row";const left=document.createElement("div"),name=document.createElement("strong"),detail=document.createElement("div"),state=document.createElement("span");
    name.textContent=job.card_label;detail.className="muted-text";detail.textContent=job.message+(job.file_count?" · "+job.file_count+" files · "+formatBytes(job.total_bytes):"");
    state.className="job-state";state.textContent=job.state.replaceAll("_"," ").toUpperCase();left.append(name,detail);row.append(left,state);container.append(row);
  });
}
function formatBytes(bytes){if(!Number.isFinite(bytes))return"Unknown";const units=["B","KB","MB","GB","TB"];let v=bytes,i=0;while(v>=1024&&i<4){v/=1024;i++;}return v.toFixed(i?1:0)+" "+units[i];}
refreshDashboard();setInterval(refreshDashboard,5000);
