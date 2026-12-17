import {useEffect,useState} from 'react'
import {api} from './api'
import type {View,GameNote} from './api'
import {EconomyTable} from './OrderEconomy'
import type {Economy} from './OrderEconomy'

type RoundInput={delayed:string[];unavailable:string[];disrupted_teams:string[];strategos:boolean}
type Request={expected_revision:number;initiative:'first'|'second';opening_denial:boolean;rounds:RoundInput[]}
type Entry={id:string;name:string;profile_id:string;group:number;domain:string;role:string;placement:string;options:string[];can_delay:boolean;opening_delayed:boolean;opening_unavailable:boolean;cautions:string[]}
type Objective={id:string;name:string;timing:string;condition:string;candidates:string[];candidate_names:string[];domains:number;unknown:string[];status:string;emphasis:string}
type Turn={round:number;focus:string;delayed:string[];unavailable:string[];disrupted_teams:string[];denial:Record<string,number>;economy:Economy;objectives:Objective[];attack_lead:string|null;backup:string|null;fireteam_quality:number;priorities:string[];warnings:string[]}
type Report={revision:number;mission_name:string;mission_revision:string|null;mission_warning:string|null;initiative:string;deployment_rules:string[];mission_rules:string[];entries:Entry[];reserve_candidate:string|null;turns:Turn[];notes:GameNote[];assumptions:string[]}
const emptyRound=():RoundInput=>({delayed:[],unavailable:[],disrupted_teams:[],strategos:true})
const initial=(revision:number):Request=>({expected_revision:revision,initiative:'first',opening_denial:true,rounds:[emptyRound(),emptyRound(),emptyRound()]})
const toggle=(items:string[],id:string)=>items.includes(id)?items.filter(x=>x!==id):[...items,id]

export function DeploymentPlan({view,save}:{view:View;save:(notes:GameNote[])=>Promise<void>}) {
  const [request,setRequest]=useState<Request>(()=>initial(view.draft.revision))
  const [report,setReport]=useState<Report|null>(null)
  const [used,setUsed]=useState('')
  const [error,setError]=useState('')
  const [pending,setPending]=useState(false)
  const [round,setRound]=useState(0)
  const [saved,setSaved]=useState(false)
  const [saving,setSaving]=useState(false)
  const changed=JSON.stringify(request)!==used
  const route='/lists/'+view.id+'/deployment-plan'
  useEffect(()=>{
    let cancelled=false
    const value=initial(view.draft.revision)
    setRequest(value);setPending(true);setError('')
    api<Report>(route,'POST',value).then(r=>{if(!cancelled){setReport(r);setUsed(JSON.stringify(value))}})
      .catch(e=>{if(!cancelled)setError(e instanceof Error?e.message:'Plan failed.')}).finally(()=>{if(!cancelled)setPending(false)})
    return ()=>{cancelled=true}
  },[view.id,view.draft.revision])
  function setRoundInput(next:RoundInput) {setRequest(r=>({...r,rounds:r.rounds.map((x,i)=>i===round?next:x)}));setSaved(false)}
  async function refresh() {
    setPending(true);setError('');setSaved(false)
    try {const result=await api<Report>(route,'POST',request);setReport(result);setUsed(JSON.stringify(request))}
    catch(e){setError(e instanceof Error?e.message:'Plan failed.')}
    finally{setPending(false)}
  }
  async function appendNotes() {
    if(!report||changed)return
    setSaving(true);setError('')
    try{await save([...view.draft.game_notes,...report.notes]);setSaved(true)}
    catch(e){setError(e instanceof Error?e.message:'Saving notes failed.')}
    finally{setSaving(false)}
  }
  const row=request.rounds[round]
  const turn=report?.turns[round]
  const name=(id:string)=>report?.entries.find(e=>e.id===id)?.name??id
  return <div className="dialog-content">
    <p>Plan deployment and three independent player-turn Order Counts. Edit scenario assumptions, then recalculate. No roster changes or automatic casualty/arrival predictions.</p>
    <fieldset disabled={pending||saving}><legend>Initiative and scenario</legend>
      <label>Playing <select value={request.initiative} onChange={e=>setRequest({...request,initiative:e.target.value as Request['initiative']})}>
        <option value="first">First</option><option value="second">Second</option></select></label>
      <label><input type="checkbox" checked={request.opening_denial} disabled={request.initiative==='second'} onChange={e=>setRequest({...request,opening_denial:e.target.checked})}/> Model worst legal opening strategic Order denial</label>
      <label>Round <select value={round} onChange={e=>setRound(Number(e.target.value))}>{[1,2,3].map((n,i)=><option key={n} value={i}>Round {n}</option>)}</select></label>
      <label><input type="checkbox" checked={row.strategos} onChange={e=>setRoundInput({...row,strategos:e.target.checked})}/> Apply eligible Strategos conversion</label>
      {report&&<details><summary>Round {round+1} availability and Fireteam assumptions</summary>
        <p>Delayed and unavailable are mutually exclusive. Availability is independent in every round.</p>
        <table><thead><tr><th>Trooper</th><th>Delayed</th><th>Unavailable</th></tr></thead><tbody>{view.draft.troopers.map(t=>{
          const entry=report.entries.find(e=>e.id===t.id)
          return <tr key={t.id}><th>G{t.group} {entry?.name??t.profile_id} <small>{t.id}</small></th>
            <td><input aria-label={'Delay '+t.id} type="checkbox" disabled={!entry?.can_delay} checked={row.delayed.includes(t.id)} onChange={()=>setRoundInput({...row,delayed:toggle(row.delayed,t.id),unavailable:row.unavailable.filter(k=>k!==t.id)})}/></td>
            <td><input aria-label={'Unavailable '+t.id} type="checkbox" checked={row.unavailable.includes(t.id)} onChange={()=>setRoundInput({...row,unavailable:toggle(row.unavailable,t.id),delayed:row.delayed.filter(k=>k!==t.id)})}/></td></tr>
        })}</tbody></table>
        {view.draft.teams.map(t=><label key={t.id}><input type="checkbox" checked={row.disrupted_teams.includes(t.id)} onChange={()=>setRoundInput({...row,disrupted_teams:toggle(row.disrupted_teams,t.id)})}/> Disrupt {t.formation} · {t.member_ids.map(name).join(' / ')}</label>)}
      </details>}
      <button type="button" disabled={!changed||pending} onClick={()=>void refresh()}>Recalculate plan</button>
    </fieldset>
    {error&&<p role="alert">{error}</p>}
    {pending&&<p role="status">Calculating deployment and budgets…</p>}
    {changed&&report&&!pending&&<p role="status">Inputs changed. The displayed report is from the previous calculation.</p>}
    {report&&<><h3>{report.mission_name} — {report.initiative} player</h3>
      {report.mission_warning&&<p role="alert">{report.mission_warning}</p>}
      <details open><summary>Deployment checklist</summary>
        {report.deployment_rules.map((s,i)=><p key={i}>{s}</p>)}
        {report.mission_rules.map((s,i)=><p key={i}>{s}</p>)}
        <p>Consider a reserve placement for {report.reserve_candidate?name(report.reserve_candidate):'no specific attack piece'} if permitted by the applicable rules. Check actual terrain and deployment restrictions.</p>
        <div style={{overflowX:'auto'}}><table><thead><tr><th>Group / trooper</th><th>Role</th><th>Placement guidance</th><th>Deployment options</th></tr></thead><tbody>{report.entries.map(e=><tr key={e.id}>
          <th>G{e.group} · {e.name}<small>{e.id}</small></th><td>{e.role}{e.opening_delayed?' · delayed':e.opening_unavailable?' · unavailable':''}</td><td>{e.placement}{e.cautions.map((c,i)=><small key={i}>{c}</small>)}</td><td>{e.options.join(', ')||'Standard placement'}</td></tr>)}</tbody></table></div>
      </details>
      <h3>Three-round overview</h3>
      <table><thead><tr><th>Round</th><th>Focus</th><th>Funded / requested</th><th>Unfunded</th><th>Flexible reserve</th></tr></thead><tbody>{report.turns.map((t,i)=><tr key={t.round}><th><button onClick={()=>setRound(i)}>Round {t.round}</button></th><td>{t.focus}</td><td>{t.economy.funded_total}/{t.economy.demand_total}</td><td>{t.economy.unmet_total}</td><td>{t.economy.groups.reduce((n,g)=>n+g.reserve,0)}</td></tr>)}</tbody></table>
      {turn&&<section><h3>Round {turn.round}: {turn.focus}</h3><p>Delayed: {turn.delayed.map(name).join(', ')||'none'} · Unavailable: {turn.unavailable.map(name).join(', ')||'none'} · Order denial: {Object.entries(turn.denial).map(([g,n])=>'G'+g+': '+n).join(', ')||'none'}</p>
        <ul>{turn.priorities.map((p,i)=><li key={i}>{p}</li>)}</ul>
        <EconomyTable economy={turn.economy}/>
        <h4>Mission objective eligibility</h4>{turn.objectives.length===0&&<p>No sourced objective definitions for this preset.</p>}
        {turn.objectives.map(o=><details key={o.id}><summary>{o.name} · {o.timing} · {o.status} ({o.domains} domains)</summary>
          <p>{o.emphasis}</p><p>{o.condition}</p><p>Available eligible profiles: {o.candidate_names.join(', ')||'none'}</p>
          {o.unknown.length>0&&<p>Unresolved eligibility: {o.unknown.map(name).join(', ')}</p>}</details>)}
        {turn.warnings.map((w,i)=><p key={i}>{w}</p>)}
      </section>}
      <details><summary>Model assumptions</summary><ul>{report.assumptions.map((a,i)=><li key={i}>{a}</li>)}</ul></details>
      <button disabled={changed||pending||saving||saved} onClick={()=>void appendNotes()}>{saving?'Saving…':saved?'Saved':'Append deployment and three round notes'}</button>
      <p>Appends four editable notes to Mission planning, preserving existing notes. Saving does not modify troop purchases.</p>
    </>}
  </div>
}
