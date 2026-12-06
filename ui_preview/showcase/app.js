const examples = {
  C27: 'Why is total revenue down this week when units sold look normal?',
  C53: 'Traffic from China fell a lot compared with last week. Is something broken?'
};
const labels = {overview:'OVERVIEW',investigate:'INVESTIGATE',report:'REPORT',history:'HISTORY & REVIEW'};
const byId = id => document.getElementById(id);
let selectedSnapshot = 'C27';
let currentRun = null;
let selectedCandidate = null;
let running = false;
let toastTimer;

async function api(path, options={}) {
  const response = await fetch(path, {cache:'no-store', ...options});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}
function post(path, body) {
  return api(path, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
}
function notify(message) {
  const box=byId('toast'); box.textContent=message; box.hidden=false;
  clearTimeout(toastTimer); toastTimer=setTimeout(()=>box.hidden=true,4500);
}
function showPage(name) {
  if (!labels[name]) return;
  document.querySelectorAll('.page').forEach(page=>{const show=page.id==='page-'+name;page.hidden=!show;page.classList.toggle('is-visible',show)});
  document.querySelectorAll('.nav-link').forEach(button=>{const active=button.dataset.page===name;button.classList.toggle('is-active',active);active?button.setAttribute('aria-current','page'):button.removeAttribute('aria-current')});
  if (location.hash!=='#'+name) history.replaceState(null,'','#'+name);
  if (name==='overview'||name==='history') loadRuns().catch(error=>notify(error.message));
  if (name==='history') loadReview().catch(error=>notify(error.message));
  window.scrollTo({top:0,behavior:'smooth'});
}
function setSelectedCase(id) {
  selectedSnapshot=id;
  byId('snapshot-select').value=id;
  byId('question-input').value=examples[id];
  document.querySelectorAll('.example-option').forEach(button=>button.classList.toggle('is-selected',button.dataset.case===id));
}
function addMessage(kind,label,text) {
  const wrapper=document.createElement('div');wrapper.className='message '+kind;
  const heading=document.createElement('span');heading.className='message-label';heading.textContent=label;
  const paragraph=document.createElement('p');paragraph.textContent=text;
  wrapper.append(heading,paragraph);byId('conversation').append(wrapper);
  byId('conversation').scrollTop=byId('conversation').scrollHeight;
}
function setThreadState(value) {byId('thread-state').textContent=value}
function sleep(ms) {return new Promise(resolve=>setTimeout(resolve,ms))}

async function beginInvestigation() {
  if (running) return;
  const question=byId('question-input').value.trim();
  if (!question) {notify('Enter a question.');byId('question-input').focus();return}
  running=true;byId('start-button').disabled=true;
  addMessage('user','YOUR QUESTION',question);
  setThreadState('STARTING');
  try {
    const started=await post('/api/runs',{question,snapshot:selectedSnapshot});
    addMessage('system','INVESTIGATION','The Investigator and Verifier are examining the selected training snapshot.');
    setThreadState('INVESTIGATING');
    let run;
    for (let attempt=0;attempt<350;attempt++) {
      await sleep(2000);
      run=await api('/api/runs/'+started.id);
      byId('budget-count').textContent=(run.tool_calls||0)+' / 15';
      if (run.status!=='running') break;
    }
    if (!run || run.status==='running') throw new Error('The investigation is taking too long. Check History for its result.');
    currentRun=run;
    if (run.status==='needs_clarification') {
      setThreadState('CLARIFY');
      addMessage('system','CLARIFICATION',run.checks?.[0]||'Please clarify the question and try again.');
      byId('question-input').focus();
    } else if (run.status==='rejected_request') {
      setThreadState('REJECTED');
      addMessage('system','REQUEST DECLINED',run.checks?.[0]||'This investigation is read-only.');
    } else if (run.status==='completed') {
      setThreadState('COMPLETE');
      addMessage('system','REPORT READY','The checked report is ready.');
      renderReport(run);showPage('report');
    } else {
      setThreadState('NEEDS REVIEW');
      addMessage('system','NEEDS REVIEW',run.checks?.[0]||run.message||'The investigation needs human review.');
      if (run.prediction || run.facts?.length) {renderReport(run);showPage('report')}
    }
    loadRuns().catch(()=>{});
  } catch (error) {
    setThreadState('STOPPED');
    addMessage('system','ERROR',error.message);
  } finally {
    running=false;byId('start-button').disabled=false;
  }
}

function formatValue(value,unit) {
  if (typeof value!=='number'||!Number.isFinite(value)) return 'N/A';
  if (unit==='%') return (value*100).toFixed(2)+'%';
  return new Intl.NumberFormat('en-US',{maximumFractionDigits:unit==='money'?2:1}).format(value);
}
function addEvidence(list, item, index=0) {
  const details=document.createElement('details');details.className='evidence-item';
  const summary=document.createElement('summary');
  const code=document.createElement('span');code.className='evidence-id';code.textContent=item.id||'Q';
  const name=document.createElement('span');name.className='evidence-name';name.textContent=item.tool||'Query';
  const plus=document.createElement('span');plus.className='evidence-expand';plus.textContent='＋';plus.setAttribute('aria-hidden','true');
  summary.append(code,name,plus);
  const text=document.createElement('p');text.textContent=item.ok
    ? `${item.row_count} returned rows. ${item.rows?.length?JSON.stringify(item.rows):'No matching rows.'}`
    : item.error||'Query failed.';
  details.append(summary,text);
  if (item.query) {const sql=document.createElement('pre');sql.className='evidence-sql';sql.textContent=item.query;details.append(sql)}
  list.append(details);
}
function renderReport(run) {
  currentRun=run;
  const prediction=run.prediction||{};
  const prose=run.prose||{};
  const facts=run.facts||[];
  const metric=run.target?.metric||prediction.metric||'';
  const fact=facts.find(row=>row.scope==='Overall question population'&&row.metric===metric&&typeof row.baseline==='number')
    ||facts.find(row=>row.metric===metric&&typeof row.baseline==='number');
  const change=fact?.baseline?((fact.current/fact.baseline)-1)*100:null;
  byId('report-case-kicker').textContent='TRAINING RUN / '+run.id+' / '+run.snapshot;
  byId('report-question').textContent=run.question;
  byId('report-state').textContent=run.status==='completed'?'CHECKED':'NEEDS REVIEW';
  byId('report-state').classList.toggle('neutral',prediction.anomaly_exists===false);
  byId('metric-label').textContent=(metric||'KPI').replaceAll('_',' ').toUpperCase();
  const changeNode=byId('metric-change');changeNode.replaceChildren();
  changeNode.append(document.createTextNode(change===null?'N/A':(change<0?'−':'+')+Math.abs(change).toFixed(1)));
  if (change!==null) {const percent=document.createElement('span');percent.textContent='%';changeNode.append(percent)}
  byId('report-cause').textContent=prediction.anomaly_exists===false?'No anomaly found':
    (prediction.root_cause_type||'Attribution needs review').replaceAll('_',' ');
  byId('report-summary').textContent=prose.conclusion||prediction.conclusion||run.checks?.[0]||'No checked conclusion available.';
  byId('report-driver').textContent='DRIVER / '+(prediction.main_driver?.value||'UNRESOLVED');
  byId('report-tools').textContent=(run.tool_calls||0)+' / 15 TOOL CALLS';
  byId('chart-unit').textContent=(fact?.unit||'').toUpperCase()+' / WEEK';
  byId('verdict-heading').textContent=run.status==='completed'?'Evidence checked.':'Human review needed.';
  byId('verdict-description').textContent=run.status==='completed'
    ? `Verifier: ${run.reviews?.at(-1)?.decision||'checked'}; report checks passed.`
    : run.checks?.[0]||'The investigation did not pass all checks.';
  byId('hypothesis-verdict').textContent=(prediction.hypothesis_check?.verdict||'NOT PROPOSED').replaceAll('_',' ').toUpperCase();
  byId('uncertainty-short').textContent=prose.uncertainty||prediction.uncertainty||'Not established';
  const chart=byId('kpi-chart');chart.replaceChildren();
  if (fact) {
    const values=[fact.comparison,fact.baseline,fact.current];
    const max=Math.max(0,...values.filter(value=>typeof value==='number'))||1;
    values.forEach(value=>{
      const item=document.createElement('div');item.className='bar-item';
      const label=document.createElement('span');label.className='bar-value';label.textContent=formatValue(value,fact.unit);
      const bar=document.createElement('div');bar.className='bar-shape';
      bar.style.setProperty('--bar-height',Math.max(6,Math.round((value||0)/max*165))+'px');
      item.append(label,bar);chart.append(item);
    });
    chart.setAttribute('aria-label',`Previous ${formatValue(fact.comparison,fact.unit)}; eight-week mean ${formatValue(fact.baseline,fact.unit)}; current ${formatValue(fact.current,fact.unit)}`);
  }
  const evidence=byId('evidence-list');evidence.replaceChildren();
  (run.evidence||[]).forEach((item,index)=>addEvidence(evidence,item,index));
}

async function openRun(id) {
  try {
    const run=await api('/api/runs/'+id);
    if (run.status==='running') {notify('This investigation is still running.');showPage('investigate');return}
    if (run.prediction||run.facts?.length) {renderReport(run);showPage('report');return}
    if (run.handoff) {showPage('history');switchHistoryTab('review');showHandoff(run);return}
    showPage('investigate');addMessage('system',run.status.toUpperCase(),run.checks?.[0]||run.message||'No report was produced.');
  } catch (error) {notify(error.message)}
}
async function loadRuns() {
  const {runs}=await api('/api/runs');
  const overview=byId('overview-runs');overview.replaceChildren();
  const tbody=byId('history-rows');tbody.replaceChildren();
  if (!runs.length) {
    const p=document.createElement('p');p.textContent='No investigations yet.';overview.append(p);
    const row=tbody.insertRow();row.insertCell().colSpan=5;row.cells[0].textContent='No investigations yet.';
    return;
  }
  runs.slice(0,3).forEach(run=>{
    const button=document.createElement('button');button.type='button';
    [run.snapshot||'TRAINING',run.question,run.status.replaceAll('_',' ').toUpperCase()].forEach((value,index)=>{
      const child=document.createElement(index===1?'strong':'span');child.textContent=value;button.append(child);
    });
    button.addEventListener('click',()=>openRun(run.id));overview.append(button);
  });
  runs.forEach(run=>{
    const row=tbody.insertRow();
    const code=document.createElement('span');code.className='case-code';code.textContent=run.id.slice(0,6);row.insertCell().append(code);
    row.insertCell().textContent=run.question;
    const status=document.createElement('span');status.className='table-status '+(run.status==='completed'?'verified':'needs-review');status.textContent=run.status.replaceAll('_',' ');row.insertCell().append(status);
    row.insertCell().textContent=(run.tool_calls||0)+' / 15';
    const button=document.createElement('button');button.type='button';button.className='text-action';button.textContent='Open';button.addEventListener('click',()=>openRun(run.id));row.insertCell().append(button);
  });
}

function switchHistoryTab(name) {
  const historyTab=name==='history';
  byId('panel-history').hidden=!historyTab;byId('panel-review').hidden=historyTab;
  [['tab-history',historyTab],['tab-review',!historyTab]].forEach(([id,active])=>{
    byId(id).classList.toggle('is-active',active);byId(id).setAttribute('aria-selected',String(active));
  });
}
function showHandoff(run) {
  selectedCandidate=null;byId('memory-detail').hidden=true;byId('handoff-detail').hidden=false;
  byId('handoff-label').textContent='HANDOFF / '+run.id.slice(0,6);
  byId('handoff-text').textContent=run.handoff||run.checks?.join('\n')||'No handoff available.';
}
async function showCandidate(id) {
  const candidate=await api('/api/memory/'+id);
  selectedCandidate=id;byId('memory-detail').hidden=false;byId('handoff-detail').hidden=true;
  byId('memory-question').textContent=candidate.question||'Review this investigation.';
  const evidence=byId('memory-evidence');evidence.replaceChildren();
  const heading=document.createElement('strong');heading.textContent=`SOURCE / ${candidate.case_id} / ${candidate.snapshot_id}`;evidence.append(heading);
  const cause=document.createElement('span');cause.textContent='Draft cause: '+(candidate.draft_cause||'Unspecified');evidence.append(cause);
  (candidate.evidence||[]).forEach(item=>{
    const details=document.createElement('details');
    const summary=document.createElement('summary');summary.textContent=item.id+' · '+item.tool;details.append(summary);
    const sql=document.createElement('pre');sql.className='evidence-sql';sql.textContent=item.query||'';details.append(sql);
    const rows=document.createElement('pre');rows.className='evidence-sql';rows.textContent=JSON.stringify(item.rows||[],null,2);details.append(rows);evidence.append(details);
  });
  byId('review-feedback').textContent='';
}
async function loadReview() {
  const [{candidates},{runs}]=await Promise.all([api('/api/memory'),api('/api/runs')]);
  const menu=byId('review-menu');menu.replaceChildren();
  const pending=candidates.filter(item=>item.status==='pending');
  const handoffs=runs.filter(item=>['failed_checks','stopped','incomplete'].includes(item.status));
  for (const item of pending) {
    const button=document.createElement('button');button.type='button';button.className='review-item';
    const type=document.createElement('span');type.className='review-item-type';type.textContent='MEMORY CANDIDATE';
    const title=document.createElement('strong');title.textContent=item.question||item.case_id;
    const caption=document.createElement('small');caption.textContent=item.case_id+' · pending human review';
    button.append(type,title,caption);button.addEventListener('click',()=>showCandidate(item.id).catch(error=>notify(error.message)));menu.append(button);
  }
  for (const item of handoffs) {
    const button=document.createElement('button');button.type='button';button.className='review-item';
    const type=document.createElement('span');type.className='review-item-type';type.textContent='HANDOFF';
    const title=document.createElement('strong');title.textContent=item.question;
    const caption=document.createElement('small');caption.textContent=item.id.slice(0,6)+' · '+item.status.replaceAll('_',' ');
    button.append(type,title,caption);button.addEventListener('click',()=>api('/api/runs/'+item.id).then(showHandoff).catch(error=>notify(error.message)));menu.append(button);
  }
  if (!pending.length&&!handoffs.length) menu.textContent='No items need review.';
  if (pending.length&&!selectedCandidate) await showCandidate(pending[0].id);
  if (!pending.length&&handoffs.length&&!selectedCandidate) showHandoff(await api('/api/runs/'+handoffs[0].id));
}
async function submitReview(action) {
  if (!selectedCandidate) {notify('Select a memory candidate.');return}
  const reviewer=byId('reviewer-name').value.trim();
  if (!reviewer) {notify('Enter your name.');byId('reviewer-name').focus();return}
  const body={reviewer};
  if (action==='approve') {
    body.text=byId('memory-text').value.trim();body.scope=byId('memory-scope').value;body.until=byId('memory-until').value;
    if (!body.text) {notify('Write a reusable rule before approving.');byId('memory-text').focus();return}
  } else {
    body.reason=byId('reject-reason').value.trim();
    if (!body.reason) {notify('Enter a rejection reason.');byId('reject-reason').focus();return}
  }
  try {
    await post('/api/memory/'+selectedCandidate+'/'+action,body);
    notify(action==='approve'?'Approved memory saved.':'Candidate rejected.');
    selectedCandidate=null;await loadReview();
  } catch (error) {notify(error.message)}
}

document.querySelectorAll('.nav-link').forEach(button=>button.addEventListener('click',()=>showPage(button.dataset.page)));
document.querySelectorAll('[data-go]').forEach(button=>button.addEventListener('click',()=>showPage(button.dataset.go)));
document.querySelectorAll('.example-option').forEach(button=>button.addEventListener('click',()=>setSelectedCase(button.dataset.case)));
byId('snapshot-select').addEventListener('change',event=>{
  selectedSnapshot=event.target.value;
  document.querySelectorAll('.example-option').forEach(button=>button.classList.remove('is-selected'));
});
byId('start-button').addEventListener('click',beginInvestigation);
byId('tab-history').addEventListener('click',()=>switchHistoryTab('history'));
byId('tab-review').addEventListener('click',()=>switchHistoryTab('review'));
byId('approve-button').addEventListener('click',()=>submitReview('approve'));
byId('reject-button').addEventListener('click',()=>submitReview('reject'));
window.addEventListener('hashchange',()=>showPage(location.hash.slice(1)||'overview'));
setSelectedCase('C27');showPage(labels[location.hash.slice(1)]?location.hash.slice(1):'overview');
api('/api/config').then(config=>{
  byId('connection-state').textContent=config.ready?'LOCAL MODEL READY':'MODEL KEY NEEDED';
  const select=byId('snapshot-select');select.replaceChildren();
  config.snapshots.forEach(id=>{const option=document.createElement('option');option.value=id;option.textContent=id;select.append(option)});
  document.querySelectorAll('.example-option').forEach(button=>button.disabled=!config.snapshots.includes(button.dataset.case));
  if (config.snapshots.includes(selectedSnapshot)) select.value=selectedSnapshot;
  else if (config.snapshots.length) {selectedSnapshot=config.snapshots[0];select.value=selectedSnapshot}
  else {byId('start-button').disabled=true;notify('No training snapshots are available.')}
}).catch(()=>{byId('connection-state').textContent='START LOCAL SERVER';notify('Start ui_server.py to connect the app.')});
