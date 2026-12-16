import {useEffect,useState} from 'react'
import {api} from './api'
import type {View} from './api'

export type Economy = {
  score:number; demand_total:number; funded_total:number; unmet_total:number; restricted_used:number; restricted_unused:number;
  groups:{group:number;slots:number;flexible:number;irregular:number;restricted_generated:number;regular_used:number;restricted_used:number;demand:number;funded:number;deficit:number;reserve:number;primary:boolean;backup:boolean}[];
  demands:{id:string;role:string;group:number;names:string[];quantity:number;weight:number}[];
  resources:{id:string;kind:string;group:number;provider:string|null;recipients:string[];quantity:number;excluded:string|null}[];
  allocations:{demand:string;resource:string;quantity:number}[];
  warnings:string[];assumptions:string[]
}
type Report={baseline:Economy;scenarios:{name:string;economy:Economy;removed:Record<string,number>;unavailable:string[]}[]}

export function EconomyTable({economy:e}:{economy:Economy}) {
  return <>
    <p>{e.funded_total}/{e.demand_total} planned activations funded · {e.unmet_total} unfunded · {e.restricted_used} restricted Orders allocated · score {e.score.toFixed(2)}</p>
    <div style={{overflowX:'auto'}}><table><thead><tr><th>Group</th><th>Slots</th><th>Flexible</th><th>Restricted generated</th><th>Regular spent</th><th>Restricted received</th><th>Funded / demand</th><th>Reserve</th></tr></thead>
      <tbody>{e.groups.map(g=><tr key={g.group}><th>G{g.group}{g.primary?' · Primary':''}{g.backup?' · Backup':''}</th><td>{g.slots}</td><td>{g.flexible}</td><td>{g.restricted_generated}</td><td>{g.regular_used}</td><td>{g.restricted_used}</td><td>{g.funded}/{g.demand}</td><td>{g.reserve}</td></tr>)}</tbody></table></div>
    <h4>Activation plan</h4>
    <table><thead><tr><th>Task / recipients</th><th>Group</th><th>Funded / requested</th><th>Order sources</th></tr></thead><tbody>{e.demands.map(d=>{
      const used=e.allocations.filter(a=>a.demand===d.id)
      return <tr key={d.id}><th>{d.role} · {d.names.join(' / ')}</th><td>{d.group}</td><td>{used.reduce((n,a)=>n+a.quantity,0)}/{d.quantity}</td><td>{used.map(a=>{const r=e.resources.find(x=>x.id===a.resource);return a.quantity+' '+(r?.kind??a.resource)+' (G'+r?.group+')'}).join(', ')||'None'}</td></tr>
    })}</tbody></table>
    {e.warnings.map(w=><p key={w}>{w}</p>)}
    <details><summary>Restricted resource ledger</summary><table><thead><tr><th>Source</th><th>Generated</th><th>Allocated</th><th>Restriction</th></tr></thead><tbody>{e.resources.filter(r=>r.kind!=='regular').map(r=><tr key={r.id}><th>{r.kind} · G{r.group} · {r.provider}</th><td>{r.quantity}</td><td>{e.allocations.filter(a=>a.resource===r.id).reduce((n,a)=>n+a.quantity,0)}</td><td>{r.excluded??r.recipients.join(', ')}</td></tr>)}</tbody></table></details>
  </>
}

export function OrderEconomy({view}:{view:View}) {
  const [report,setReport]=useState<Report|null>(null)
  const [error,setError]=useState('')
  const [selected,setSelected]=useState(-1)
  useEffect(()=>{
    let cancelled=false
    api<Report>('/lists/'+view.id+'/order-economy').then(r=>{if(!cancelled)setReport(r)}).catch(e=>{if(!cancelled)setError(e instanceof Error?e.message:'Order report failed.')})
    return ()=>{cancelled=true}
  },[view.id,view.draft.revision])
  const economy=report && (selected<0?report.baseline:report.scenarios[selected]?.economy??report.baseline)
  return <div className="dialog-content"><p>Illustrative single-turn activation plan. Restricted Orders are shared resources, not extra flexible Orders. Reserve Orders can fund unplanned movement and responses.</p>
    {error&&<p role="alert">{error}</p>}
    {!report&&!error&&<p>Calculating Order allocation…</p>}
    {report&&economy&&<><label>Scenario <select value={selected} onChange={e=>setSelected(Number(e.target.value))}><option value={-1}>Baseline</option>{report.scenarios.map((s,i)=><option key={s.name} value={i}>{s.name}</option>)}</select></label>
      <EconomyTable economy={economy}/><h4>Assumptions</h4><ul>{economy.assumptions.map(a=><li key={a}>{a}</li>)}</ul></>}
  </div>
}
