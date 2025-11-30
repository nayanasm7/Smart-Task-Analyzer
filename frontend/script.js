document.getElementById("analyze").addEventListener("click", async ()=>{
  const raw = document.getElementById("bulk").value.trim();
  if(!raw){ alert("Paste tasks JSON array first"); return; }
  let tasks;
  try{ tasks = JSON.parse(raw); if(!Array.isArray(tasks)) throw new Error("Not an array"); }catch(e){ alert("Invalid JSON: "+e.message); return; }
  const strategy = document.getElementById("strategy").value;
  const api = document.getElementById("api").textContent.replace(/\/$/,"");
  const body = { tasks, strategy };
  try{
    const resp = await fetch(api + "/analyze/", { method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify(body) });
    if(!resp.ok){ const txt = await resp.text(); throw new Error(txt); }
    const data = await resp.json();
    renderResults(data);
  }catch(e){ alert("Error: "+e.message); }
});

document.getElementById("suggest").addEventListener("click", async ()=>{
  const raw = document.getElementById("bulk").value.trim();
  if(!raw){ alert("Paste tasks JSON array first"); return; }
  let tasks;
  try{ tasks = JSON.parse(raw); if(!Array.isArray(tasks)) throw new Error("Not an array"); }catch(e){ alert("Invalid JSON: "+e.message); return; }
  const strategy = document.getElementById("strategy").value;
  const api = document.getElementById("api").textContent.replace(/\/$/,"");
  const qp = encodeURIComponent(JSON.stringify(tasks));
  try{
    const resp = await fetch(api + "/suggest/?tasks=" + qp + "&strategy=" + encodeURIComponent(strategy));
    if(!resp.ok){ const txt = await resp.text(); throw new Error(txt); }
    const data = await resp.json();
    renderSuggestions(data);
  }catch(e){ alert("Error: "+e.message); }
});

function renderResults(data){
  const out = document.getElementById("out");
  out.innerHTML = "";
  if(data.cycles && data.cycles.length){
    const w = document.createElement("div"); w.className="task medium"; w.textContent = "Warning: circular dependencies detected: " + JSON.stringify(data.cycles); out.appendChild(w);
  }
  (data.results || []).forEach(t=>{
    const el = document.createElement("div");
    el.className = "task " + (t.score>=120 ? "high" : (t.score>=80 ? "medium":"low"));
    el.innerHTML = `<div><strong>${t.title}</strong><div class="muted">${t.estimated_hours}h · importance ${t.importance} · due ${t.due_date||'—'}</div><div class="explain">${t.explanation}</div></div><div style="text-align:right"><strong>${t.score}</strong></div>`;
    out.appendChild(el);
  });
}

function renderSuggestions(data){
  const out = document.getElementById("out");
  out.innerHTML = "<h4>Top suggestions</h4>";
  if(data.suggestions && data.suggestions.length){
    data.suggestions.forEach(s=>{
      const el = document.createElement("div");
      el.className = "task " + (s.score>=120 ? "high" : (s.score>=80?"medium":"low"));
      el.innerHTML = `<div><strong>${s.title}</strong><div class="muted">${s.estimated_hours}h · importance ${s.importance} · due ${s.due_date||'—'}</div><div class="explain">${s.why || 'Suggested'}</div></div><div style="text-align:right"><strong>${s.score}</strong></div>`;
      out.appendChild(el);
    });
  } else {
    out.innerHTML += "<div class='task low'>No suggestions</div>";
  }
}
