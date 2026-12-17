import {useState} from 'react'
import {api} from './api'
import type {View} from './api'

type Preset='armour'|'evasion'|'long-range'|'close-pressure'|'hacking'|'balanced'
export type OpponentSpec={preset:Preset;army_code:string|null;distance:number;active_fraction:number}
type Route={trooper_id:string;name:string;domain:string;group:number;weapon:string;opponent_weapon:string;utility:number;available_orders:number|null;funded_utility:number;wound:number;incoming_wound:number;neutralize:number;expected_orders:number|null;unmodelled:string[]}
export type OpponentReport={name:string;source:string;distance:number;active_fraction:number;score:number;
  threats:{id:string;name:string;quantity:number;bs:number;arm:number;bts:number;wounds:number;mimetism:number;active:Route|null;backup:Route|null;reactive:Route|null;notes:string[];score:number}[];
  counters:{pressure:string;tools:string[];domains:number;conditional:boolean}[];warnings:string[];assumptions:string[]}
const defaults=():OpponentSpec=>({preset:'balanced',army_code:null,distance:24,active_fraction:.75})
const pct=(n:number)=>(n*100).toFixed(1)+'%'

function RouteDetail({route}:{route:Route|null}) {
  if(!route)return <span>No supported route</span>
  return <div><strong>{route.name} · G{route.group}</strong><small>{route.weapon} vs {route.opponent_weapon}</small>
    <div>Wound {pct(route.wound)} · Receive {pct(route.incoming_wound)} · Exhaust {pct(route.neutralize)}</div>
    <small>Utility {route.utility.toFixed(3)} · Adjusted {route.funded_utility.toFixed(3)}{route.available_orders!==null?' · Individual eligible Orders '+route.available_orders:''} · Expected repeated exchanges {route.expected_orders?.toFixed(2)??'—'}</small>
    {route.unmodelled.length>0&&<small>Unmodelled: {route.unmodelled.join(', ')}</small>}
  </div>
}

export function OpponentTable({report:r}:{report:OpponentReport}) {
  return <><p><strong>{r.name}</strong> · {r.source} · {r.distance}" · Active emphasis {pct(r.active_fraction)} · Matchup score {r.score.toFixed(2)}/24</p>
    <div style={{overflowX:'auto'}}><table><thead><tr><th>Sampled threat</th><th>Active route</th><th>Independent backup</th><th>Reactive route</th></tr></thead>
      <tbody>{r.threats.map(t=><tr key={t.id}><th>{t.name} ×{t.quantity}<small>{t.id} · BS{t.bs} ARM{t.arm}/BTS{t.bts} · {t.wounds} VITA/STR · Mim {t.mimetism?'-'+t.mimetism:'none'}</small>
        {t.notes.length>0&&<small>Unmodelled: {t.notes.join(', ')}</small>}</th><td><RouteDetail route={t.active}/></td><td><RouteDetail route={t.backup}/></td><td><RouteDetail route={t.reactive}/></td></tr>)}</tbody></table></div>
    <h4>Technical counter capability evidence</h4><table><thead><tr><th>Pressure</th><th>Usable tools</th><th>Independent domains</th></tr></thead><tbody>
      {r.counters.map(c=><tr key={c.pressure}><th>{c.pressure}</th><td>{c.tools.join(', ')||'None identified'}</td><td>{c.domains}</td></tr>)}</tbody></table>
    {r.warnings.map((w,i)=><p key={i}>{w}</p>)}
    <details><summary>Matchup assumptions</summary><ul>{r.assumptions.map(a=><li key={a}>{a}</li>)}</ul></details>
  </>
}

export function OpponentSettings({view,value,onChange,disabled}:{view:View;value:OpponentSpec|null;onChange:(value:OpponentSpec|null)=>void;disabled:boolean}) {
  const [preview,setPreview]=useState<OpponentReport|null>(null)
  const [previewKey,setPreviewKey]=useState('')
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const configKey=JSON.stringify(value)
  const update=(next:OpponentSpec|null)=>{onChange(next);setError('')}
  async function inspect() {
    if(!value)return
    setBusy(true);setError('')
    try{setPreview(await api<OpponentReport>('/lists/'+view.id+'/opponent-matchup','POST',value));setPreviewKey(configKey)}
    catch(e){setPreview(null);setError(e instanceof Error?e.message:'Matchup failed.')}
    finally{setBusy(false)}
  }
  return <fieldset disabled={disabled||busy}><legend>Opponent-specific optimization (optional)</legend>
    <label><input type="checkbox" checked={!!value} onChange={e=>update(e.target.checked?defaults():null)}/> Enable opponent matchup</label>
    {value&&<>
      <label>Threat source <select value={value.army_code===null?'preset':'army'} onChange={e=>update({...value,army_code:e.target.value==='army'?'':null})}>
        <option value="preset">Fictional threat preset</option><option value="army">Opponent Army code / official link</option></select></label>
      {value.army_code===null?<label>Threat preset <select value={value.preset} onChange={e=>update({...value,preset:e.target.value as Preset})}>
        <option value="balanced">Balanced</option><option value="armour">Heavy armour</option><option value="evasion">Evasion / concealment</option>
        <option value="long-range">Long-range ARO</option><option value="close-pressure">Close pressure</option><option value="hacking">Hacking pressure</option>
      </select></label>:<label>Opponent Army code or official list link<textarea required rows={3} maxLength={16000} value={value.army_code} onChange={e=>update({...value,army_code:e.target.value})}/></label>}
      <label>Engagement distance (inches)<input type="number" min={1} max={96} required value={value.distance} onChange={e=>update({...value,distance:+e.target.value})}/></label>
      <label>Active exchange emphasis (0 = reactive, 1 = active)<input type="number" min={0} max={1} step={.05} required value={value.active_fraction} onChange={e=>update({...value,active_fraction:+e.target.value})}/></label>
      <p>Opponent codes are decoded locally; they do not provide Fireteams or positions. At most four supported threat profiles are sampled. Opponent settings do not alter or save the opponent roster.</p>
      <button type="button" disabled={busy||value.army_code!==null&&!value.army_code.trim()||value.distance<1||value.distance>96||value.active_fraction<0||value.active_fraction>1} onClick={()=>void inspect()}>{busy?'Analyzing…':'Preview current matchup'}</button>
      {error&&<p role="alert">{error}</p>}
      {preview&&previewKey===configKey&&<OpponentTable report={preview}/>}
    </>}
  </fieldset>
}
