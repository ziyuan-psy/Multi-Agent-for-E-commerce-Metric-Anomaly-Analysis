const examples = {
  C01: 'Why did the return rate rise noticeably this week compared with last week?',
  C23: 'Total revenue dropped this week while orders held up. Did we cut prices?',
  C32: 'Customers are waiting longer for their packages this week. Why did delivery time go up?'
};
const labels = {overview:'OVERVIEW',investigate:'INVESTIGATE',report:'REPORT',history:'HISTORY & REVIEW'};
const byId = id => document.getElementById(id);
let selectedSnapshot = 'C01';
let mode = 'saved';
let liveSnapshots = [];
let overviewCases = [];
let selectedOverviewCase = 'C23';
let currentRun = null;
let selectedCandidate = null;
let running = false;
let toastTimer;
const askedCases = new Set();
const reviewDecisions = new Map();
const liveRunIds = new Set();
const liveThreadIds = new Set(JSON.parse(localStorage.getItem('lookSignalThreadIds')||'[]'));
let liveThreadId = null;
function rememberThread(id) {
  liveThreadIds.add(id);
  localStorage.setItem('lookSignalThreadIds',JSON.stringify([...liveThreadIds].slice(-30)));
  localStorage.setItem('lookSignalCurrentThread',id);
}

const archivePromise=fetch('saved.json').then(response=>{
  if(!response.ok) throw new Error('Saved reports could not be loaded.');
  return response.json();
});
const overviewPromise=fetch('overview.json').then(response=>{
  if(!response.ok) throw new Error('Case overview could not be loaded.');
  return response.json();
});
const reviewId = id => 'sample-'+id.toLowerCase();
const reviewCase = id => Object.keys(examples).find(key => reviewId(key)===id);
function reviewStatus(id) {return reviewDecisions.get(id)||'pending'}
async function liveApi(path, options={}) {
  const response=await fetch(path,{cache:'no-store',...options});
  const data=await response.json();
  if(!response.ok) throw new Error(data.error||`Request failed (${response.status})`);
  return data;
}
async function api(path) {
  const archive=await archivePromise;
  if(path==='/api/config') return liveApi(path);
  if(path==='/api/runs') {
    const threads=await Promise.all([...liveThreadIds].map(id=>liveApi('/api/threads/'+id).catch(()=>null)));
    const live=threads.filter(Boolean).flatMap(thread=>thread.turns.filter(turn=>turn.run_id).map(turn=>({id:turn.run_id,status:turn.status,question:turn.question,snapshot:thread.snapshot,tool_calls:thread.tool_calls})));
    return {runs:[...Object.values(archive.runs).filter(run=>askedCases.has(run.id)).map(({id,status,question,snapshot,tool_calls})=>({id,status,question,snapshot,tool_calls})),...live]};
  }
  if(path.startsWith('/api/runs/')) {
    const runId=path.split('/').at(-1);
    if(archive.runs[runId]) return archive.runs[runId];
    for(const threadId of liveThreadIds) {
      const thread=await liveApi('/api/threads/'+threadId).catch(()=>null);
      const index=thread?.turns.findIndex(turn=>turn.run_id===runId)??-1;
      if(index>=0) return liveApi('/api/threads/'+threadId+'/turns/'+(index+1));
    }
    return liveApi(path);
  }
  if(path==='/api/memory') return {candidates:[...askedCases].map(id=>({id:reviewId(id),status:reviewStatus(id),case_id:id,question:examples[id],metric:archive.runs[id].prediction.metric,country:null}))};
  if(path.startsWith('/api/memory/')) {
    const id=reviewCase(path.split('/').at(-1));
    if(id && askedCases.has(id)) return {id:reviewId(id),status:reviewStatus(id),case_id:id,snapshot_id:'snap'+id.slice(1),question:examples[id],metric:archive.runs[id].prediction.metric,country:null,draft_cause:archive.runs[id].prediction.root_cause_type,evidence:archive.runs[id].evidence};
  }
  throw new Error('This is a saved-results demo.');
}
async function post(path) {
  const id=reviewCase(path.split('/')[3]);
  if(id && askedCases.has(id) && path.startsWith('/api/memory/'+reviewId(id)+'/')) {
    const action=path.split('/').at(-1);
    if(!['approve','reject'].includes(action)) throw new Error('Unknown review action.');
    reviewDecisions.set(id,action==='approve'?'approved':'rejected');
    return {status:reviewStatus(id)};
  }
  throw new Error('This demo does not run new investigations.');
}
function notify(message) {
  const box=byId('toast'); box.textContent=message; box.hidden=false;
  clearTimeout(toastTimer); toastTimer=setTimeout(()=>box.hidden=true,4500);
}
function dashboardValue(value,unit) {
  if(unit==='percent') return (value*100).toFixed(1)+'%';
  if(unit==='money') return '$'+Math.round(value).toLocaleString('en-US');
  if(unit==='days') return value.toFixed(2)+' days';
  return Math.round(value).toLocaleString('en-US');
}
function renderCaseDashboard(id) {
  const item=overviewCases.find(row=>row.id===id);
  if(!item) return;
  selectedOverviewCase=id;
  document.querySelectorAll('.case-list-item').forEach(button=>{
    const active=button.dataset.case===id;
    button.classList.toggle('is-active',active);
    button.setAttribute('aria-pressed',String(active));
  });
  byId('case-detail-code').textContent=id;
  byId('case-detail-scope').textContent=item.scope.toUpperCase()+' · NOV 2–8, 2026';
  byId('case-detail-title').textContent=item.label;
  byId('case-detail-value').textContent=dashboardValue(item.current,item.unit);
  byId('case-detail-change').textContent=(item.change_percent>=0?'+':'−')+Math.abs(item.change_percent).toFixed(1)+'%';
  byId('case-detail-question').textContent=item.question;
  const compare=byId('case-compare');compare.replaceChildren();
  const max=Math.max(item.previous,item.baseline,item.current,1);
  [['Previous week',item.previous],['Eight-week mean',item.baseline],['Current week',item.current]].forEach(([label,value])=>{
    const row=document.createElement('div');row.className='case-compare-row';
    const caption=document.createElement('span');caption.textContent=label;
    const track=document.createElement('div');track.className='case-compare-track';
    const bar=document.createElement('div');bar.className='case-compare-bar';
    bar.style.width=Math.max(4,value/max*100)+'%';track.append(bar);
    const number=document.createElement('strong');number.textContent=dashboardValue(value,item.unit);
    row.append(caption,track,number);compare.append(row);
  });
  compare.setAttribute('aria-label',`${item.label}: previous ${dashboardValue(item.previous,item.unit)}, eight-week mean ${dashboardValue(item.baseline,item.unit)}, current ${dashboardValue(item.current,item.unit)}`);
}
overviewPromise.then(data=>{
  overviewCases=data.cases||[];
  const list=byId('case-list');list.replaceChildren();
  overviewCases.forEach(item=>{
    const button=document.createElement('button');button.type='button';button.className='case-list-item';
    button.dataset.case=item.id;
    const code=document.createElement('span');code.textContent=item.id;
    const name=document.createElement('strong');name.textContent=item.label;
    const change=document.createElement('span');change.textContent=(item.change_percent>=0?'+':'−')+Math.abs(item.change_percent).toFixed(1)+'%';
    button.append(code,name,change);
    button.addEventListener('click',()=>renderCaseDashboard(item.id));list.append(button);
  });
  renderCaseDashboard(mode==='live'?selectedSnapshot:selectedOverviewCase);
}).catch(error=>notify(error.message));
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
  if(running) return;
  mode='saved';
  liveThreadId=null;localStorage.removeItem('lookSignalCurrentThread');
  selectedSnapshot=id;
  byId('snapshot-select').value='saved:'+id;
  byId('question-input').value=examples[id];
  byId('start-button').textContent='Explore question';
  byId('live-option').classList.remove('is-selected');
  byId('followup-option').disabled=false;
  document.querySelectorAll('.example-option[data-case]').forEach(button=>button.classList.toggle('is-selected',button.dataset.case===id));
  archivePromise.then(archive=>{
    const item=archive.followups[id];
    const button=byId('followup-option');
    button.textContent=item.question;
    button.onclick=()=>{byId('question-input').value=item.question;byId('question-input').focus()};
  });
}
function selectLiveCase(id, restoring=false) {
  if(running || !liveSnapshots.includes(id)) return;
  mode='live';selectedSnapshot=id;
  renderCaseDashboard(id);
  liveThreadId=null;
  if(!restoring) localStorage.removeItem('lookSignalCurrentThread');
  byId('snapshot-select').value='live:'+id;
  byId('question-input').value='';
  byId('question-input').placeholder='Ask a new question about the selected training snapshot.';
  byId('start-button').textContent='Start investigation';
  byId('live-option').classList.add('is-selected');
  byId('followup-option').disabled=true;
  document.querySelectorAll('.example-option[data-case]').forEach(button=>button.classList.remove('is-selected'));
  byId('question-input').focus();
}
async function refreshQuota() {
  const config=await liveApi('/api/config');
  byId('live-remaining').textContent=config.runs_remaining+' live investigations remaining';
  byId('live-option').disabled=!config.ready||!liveSnapshots.length;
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
const responseDelayMs=7000;

async function beginInvestigation() {
  if (running) return;
  const question=byId('question-input').value.trim();
  if (!question) {notify('Enter a question.');byId('question-input').focus();return}
  running=true;byId('start-button').disabled=true;
  addMessage('user','YOUR QUESTION',question);
  setThreadState('READY');
  try {
    if(mode==='live') {
      setThreadState('INVESTIGATING');
      const endpoint=liveThreadId?'/api/threads/'+liveThreadId+'/messages':'/api/threads';
      const response=await liveApi(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({question,snapshot:selectedSnapshot})});
      if(['clarify','unsupported','rejected','new_thread'].includes(response.status)) {
        setThreadState(response.status.toUpperCase());addMessage('system','RESPONSE',response.message);return;
      }
      liveThreadId=response.id;rememberThread(response.id);
      if(response.status==='completed'&&response.turns.at(-1)?.answer) {
        byId('budget-count').textContent=response.tool_calls+' / 15';
        setThreadState('ANSWERED');addMessage('system','CHECKED EVIDENCE',response.turns.at(-1).answer);
        byId('start-button').textContent=response.remaining_turns?'Ask follow-up':'Start new investigation';
        if(!response.remaining_turns) liveThreadId=null;
        return;
      }
      if(response.run?.id) liveRunIds.add(response.run.id);
      refreshQuota().catch(()=>{});
      addMessage('system','LIVE INVESTIGATION','The Investigator and Verifier are reviewing this question.');
      let thread=response,liveRun;
      for(let attempt=0;attempt<350;attempt++) {
        await sleep(2000);
        thread=await liveApi('/api/threads/'+response.id);
        byId('budget-count').textContent=(thread.tool_calls||0)+' / 15';
        if(thread.status!=='running') break;
      }
      if(thread.status==='running') throw new Error('The investigation is taking longer than expected. Check History later.');
      liveRun=thread.run;
      liveRun.tool_calls=thread.tool_calls;
      byId('start-button').textContent=thread.remaining_turns?'Ask follow-up':'Start new investigation';
      if(!thread.remaining_turns) liveThreadId=null;
      if(liveRun.answer) {
        setThreadState('ANSWERED');addMessage('system','CHECKED EVIDENCE',liveRun.answer);
        loadRuns().catch(()=>{});return;
      }
      currentRun=liveRun;
      if(liveRun.status==='completed') {
        setThreadState('REPORT');
        addMessage('system','REPORT','The checked report is ready.');
        renderReport(liveRun);showPage('report');
      } else if(liveRun.status==='needs_clarification') {
        setThreadState('CLARIFY');addMessage('system','CLARIFICATION',liveRun.checks?.[0]||'Please clarify the question.');
      } else if(liveRun.status==='rejected_request') {
        setThreadState('REJECTED');addMessage('system','REQUEST DECLINED',liveRun.checks?.[0]||'This investigation is read-only.');
      } else {
        setThreadState('NEEDS REVIEW');addMessage('system','NEEDS REVIEW',liveRun.checks?.[0]||liveRun.message||'This investigation needs human review.');
        if(liveRun.prediction||liveRun.facts?.length) {renderReport(liveRun);showPage('report')}
      }
      loadRuns().catch(()=>{});
      return;
    }
    const archive=await archivePromise;
    const run=archive.runs[selectedSnapshot];
    const followup=archive.followups[selectedSnapshot];
    if(question.toLowerCase()===examples[selectedSnapshot].toLowerCase()) {
      setThreadState('PREPARING REPORT');
      await sleep(responseDelayMs);
      askedCases.add(selectedSnapshot);
      currentRun=run;
      byId('budget-count').textContent=run.tool_calls+' / 15';
      setThreadState('REPORT');
      addMessage('system','REPORT','Investigator and Verifier findings are ready to explore.');
      renderReport(run);showPage('report');
    } else if(question.toLowerCase()===followup.question.toLowerCase()) {
      setThreadState('PREPARING ANSWER');
      await sleep(responseDelayMs);
      askedCases.add(selectedSnapshot);
      setThreadState('FOLLOW-UP');
      addMessage('system','EVIDENCE ANSWER',followup.answer);
    } else {
      addMessage('system','AVAILABLE QUESTIONS','This recorded demo includes three case questions and one follow-up per case. Choose a question on the right.');
    }
  } catch (error) {
    setThreadState('UNAVAILABLE');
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
  byId('report-case-kicker').textContent=(examples[run.id]?'RECORDED CASE / ':'LIVE RUN / ')+run.id;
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
    if (run.answer) {showPage('investigate');addMessage('system','CHECKED EVIDENCE',run.answer);return}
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
  if (!pending.length&&!handoffs.length) {
    menu.textContent='No items need review.';
    selectedCandidate=null;byId('memory-detail').hidden=true;byId('handoff-detail').hidden=true;
  }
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
    notify(action==='approve'?'Review saved for this page session.':'Rejection saved for this page session.');
    selectedCandidate=null;await loadReview();
  } catch (error) {notify(error.message)}
}

document.querySelectorAll('.nav-link').forEach(button=>button.addEventListener('click',()=>showPage(button.dataset.page)));
document.querySelectorAll('[data-go]').forEach(button=>button.addEventListener('click',()=>showPage(button.dataset.go)));
byId('overview-jump').addEventListener('click',()=>byId('case-dashboard-heading').scrollIntoView({behavior:'smooth'}));
byId('case-investigate').addEventListener('click',()=>{
  const item=overviewCases.find(row=>row.id===selectedOverviewCase);
  if(!item||!liveSnapshots.includes(item.id)) {notify('This live case is unavailable.');return}
  selectLiveCase(item.id);
  byId('question-input').value=item.question;
  showPage('investigate');
});
document.querySelectorAll('.example-option[data-case]').forEach(button=>button.addEventListener('click',()=>setSelectedCase(button.dataset.case)));
byId('snapshot-select').addEventListener('change',event=>{
  const [kind,id]=event.target.value.split(':');
  if(kind==='live') selectLiveCase(id); else setSelectedCase(id);
});
byId('live-option').addEventListener('click',()=>selectLiveCase(liveSnapshots[0]));
byId('start-button').addEventListener('click',beginInvestigation);
byId('tab-history').addEventListener('click',()=>switchHistoryTab('history'));
byId('tab-review').addEventListener('click',()=>switchHistoryTab('review'));
byId('approve-button').addEventListener('click',()=>submitReview('approve'));
byId('reject-button').addEventListener('click',()=>submitReview('reject'));
window.addEventListener('hashchange',()=>showPage(location.hash.slice(1)||'overview'));
showPage(labels[location.hash.slice(1)]?location.hash.slice(1):'overview');
api('/api/config').then(async config=>{
  liveSnapshots=config.snapshots||[];
  const select=byId('snapshot-select');select.replaceChildren();
  for(const id of Object.keys(examples)) {
    const option=document.createElement('option');option.value='saved:'+id;option.textContent='Recorded / '+id;select.append(option);
  }
  for(const id of liveSnapshots) {
    const option=document.createElement('option');option.value='live:'+id;option.textContent='Live / '+id+' · '+(config.case_metrics?.[id]||'KPI').replaceAll('_',' ');select.append(option);
  }
  const previous=localStorage.getItem('lookSignalCurrentThread');
  const restored=previous?await liveApi('/api/threads/'+previous).catch(()=>null):null;
  if(restored&&liveSnapshots.includes(restored.snapshot)) {
    selectLiveCase(restored.snapshot,true);
    if(restored.status==='completed'&&restored.remaining_turns) liveThreadId=restored.id;
    byId('start-button').textContent=restored.remaining_turns?'Ask follow-up':'Start new investigation';
    byId('budget-count').textContent=restored.tool_calls+' / 15';
    for(const turn of restored.turns) {
      addMessage('user','YOUR QUESTION',turn.question);
      if(turn.answer) addMessage('system','CHECKED EVIDENCE',turn.answer);
    }
    if(restored.run?.status==='completed'&&restored.run.prediction) {
      renderReport(restored.run);
      if(!location.hash||location.hash==='#investigate') showPage('report');
    }
  } else setSelectedCase('C01');
  byId('live-remaining').textContent=config.runs_remaining+' live investigations remaining';
  byId('live-option').disabled=!config.ready||!config.runs_remaining||!liveSnapshots.length;
  byId('connection-state').textContent='RECORDED + LIVE · PROTECTED';
}).catch(()=>{
  const select=byId('snapshot-select');select.replaceChildren();
  for(const id of Object.keys(examples)) {
    const option=document.createElement('option');option.value='saved:'+id;option.textContent='Recorded / '+id;select.append(option);
  }
  setSelectedCase('C01');
  byId('live-option').disabled=true;
  byId('live-remaining').textContent='Live service unavailable';
  byId('connection-state').textContent='RECORDED CASES ONLY';
});
