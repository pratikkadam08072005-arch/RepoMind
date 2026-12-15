let projectId = null;
const $ = id => document.getElementById(id);
const fileInput = $("file"), uploadBtn = $("upload"), analyzeBtn = $("analyze");
fileInput.addEventListener("change", () => {
  const f = fileInput.files[0];
  $("filename").textContent = f ? f.name : "No file selected";
  uploadBtn.disabled = !f;
});
function message(text, error=false) { $("message").textContent=text; $("message").className="message"+(error?" error":""); }
uploadBtn.addEventListener("click", async () => {
  const f=fileInput.files[0]; if(!f)return;
  uploadBtn.disabled=true; message("Uploading and safely extracting repository...");
  try {
    const fd=new FormData(); fd.append("file",f);
    const r=await fetch("/api/repositories/upload",{method:"POST",body:fd});
    const d=await r.json(); if(!r.ok)throw new Error(d.detail||"Upload failed");
    projectId=d.project_id; analyzeBtn.disabled=false; message(d.message+" Project ID: "+projectId);
  } catch(e){message(e.message,true)} finally{uploadBtn.disabled=false}
});
analyzeBtn.addEventListener("click", async()=>{
  if(!projectId)return;
  analyzeBtn.disabled=true; message("Analyzing source files, AST symbols and imports...");
  try{
    const r=await fetch("/api/repositories/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({project_id:projectId})});
    const d=await r.json();if(!r.ok)throw new Error(d.detail||"Analysis failed");
    render(d);$("results").classList.remove("hidden");message("Analysis completed. Scroll down to inspect the report.");
  }catch(e){message(e.message,true)}finally{analyzeBtn.disabled=false}
});
function esc(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function table(headers, rows){return `<table><thead><tr>${headers.map(x=>`<th>${esc(x)}</th>`).join("")}</tr></thead><tbody>${rows.length?rows.map(row=>`<tr>${row.map(x=>`<td>${x}</td>`).join("")}</tr>`).join(""):`<tr><td colspan="${headers.length}">No records discovered.</td></tr>`}</tbody></table>`}
function render(d){
 const s=d.summary;$("project").textContent="PROJECT "+d.project_id;
 $("stats").innerHTML=[["Files scanned",s.files_scanned],["Symbols found",s.symbols_found],["Dependencies",s.dependencies_found],["Tests discovered",s.tests_found],["Lines of code",s.total_loc],["Parse errors",s.parse_errors],["Avg. complexity",s.average_complexity_per_file],["Language","Python"]].map(x=>`<div class="stat"><b>${esc(x[1])}</b><span>${esc(x[0])}</span></div>`).join("");
 $("risks").innerHTML=d.risk_hotspots.length?d.risk_hotspots.map(x=>`<div class="rowitem"><code>${esc(x.file)}</code><span class="pill ${x.risk_level}">${x.risk_level} · ${x.risk_score}</span><div class="muted">${x.loc} LOC · ${x.functions} functions · complexity ${x.complexity}</div></div>`).join(""):"No Python files found.";
 $("tests").innerHTML=d.tests.length?d.tests.map(x=>`<div class="rowitem"><code>${esc(x.name)}</code><div class="muted">${esc(x.file)}:${x.line}</div></div>`).join(""):"No test functions discovered.";
 $("deps").innerHTML=table(["Source file","Imports local file"],d.dependencies.map(x=>[esc(x.source),esc(x.target)]));
 $("symbols").innerHTML=table(["Name","Type","File","Line"],d.symbols.slice(0,150).map(x=>[esc(x.name),esc(x.kind),esc(x.file),x.line]));
 $("limits").innerHTML=d.limitations.map(x=>`<li>${esc(x)}</li>`).join("")+(d.parse_errors.length?`<li>${d.parse_errors.length} file(s) could not be parsed. See API response for details.</li>`:"");
}
