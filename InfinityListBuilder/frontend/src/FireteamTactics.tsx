import {useEffect,useState} from 'react'
import {api} from './api'
import type {View} from './api'

type Team = {id:string;name:string;formation:string;group:number;level:number;points:number;lead:string|null;
  lead_points:number;escort_points:number;roles:string[];score:number;warnings:string[];linked_active:number|null;solo_active:number|null;
  funded_activations:number;demanded_activations:number;disruption:string|null;
  members:{id:string;name:string;profile_id:string;points:number;mov:[number,number];roles:string[]}[];
  factors:{name:string;score:number;reason:string}[]}
export type TeamReport={score:number;teams:Team[];warnings:string[];assumptions:string[]}
type Scenario={label:string;level:number;regular_orders:number;combat_delta:number;economy_delta:number;structural_delta:number;funded:number;demand:number;disruption:string|null}
type Detail={baseline:TeamReport;details:{team:Team;scenarios:Scenario[]}[]}
const fmt=(n:number)=>n.toFixed(2)
const signed=(n:number)=>(n>0?'+':'')+fmt(n)

export function FireteamTable({report}:{report:TeamReport}) {
  return <><p>Structural quality: {fmt(report.score)} (combat and Order scores are separate).</p>
    <div style={{overflowX:'auto'}}><table><thead><tr><th>Team</th><th>Group / Level</th><th>Members</th><th>Points</th><th>Lead / escort points</th><th>Active linked / solo</th><th>Funded tasks</th><th>Structural score</th></tr></thead>
      <tbody>{report.teams.map(t=><tr key={t.id}><th>{t.name} · {t.formation}</th><td>{t.group} / {t.level}</td><td>{t.members.length}</td><td>{t.points}</td><td>{t.lead_points} / {t.escort_points}</td>
        <td>{t.linked_active===null?'—':fmt(t.linked_active)} / {t.solo_active===null?'—':fmt(t.solo_active)}</td><td>{t.funded_activations}/{t.demanded_activations}</td><td>{fmt(t.score)}</td></tr>)}</tbody></table></div>
    {!report.teams.length&&<p>No Fireteams in this list.</p>}
    {report.warnings.map((w,i)=><p key={i}>{w}</p>)}
  </>
}

export function FireteamTactics({view}:{view:View}) {
  const [report,setReport]=useState<Detail|null>(null)
  const [error,setError]=useState('')
  useEffect(()=>{
    let cancelled=false
    api<Detail>('/lists/'+view.id+'/fireteam-tactics').then(r=>{if(!cancelled)setReport(r)}).catch(e=>{if(!cancelled)setError(e instanceof Error?e.message:'Fireteam report failed.')})
    return ()=>{cancelled=true}
  },[view.id,view.draft.revision])
  return <div className="dialog-content">
    <p>Assess complementary roles, shared movement, package cost and resilience without counting shooting or Orders twice. Scores are tactical heuristics, not legality decisions.</p>
    {error&&<p role="alert">{error}</p>}
    {!report&&!error&&<p>Evaluating Fireteams…</p>}
    {report&&<><FireteamTable report={report.baseline}/>
      {report.details.map(d=><details key={d.team.id} open><summary>{d.team.name} · {d.team.formation} · {d.team.id}</summary>
        <h4>Members and tactical fit</h4><table><thead><tr><th>Profile</th><th>Points</th><th>MOV</th><th>Roles</th></tr></thead><tbody>{d.team.members.map(m=><tr key={m.id}><th>{m.name}{m.id===d.team.lead?' (selected lead)':''}<small>{m.profile_id}</small></th><td>{m.points}</td><td>{m.mov.join('-')}</td><td>{m.roles.join(', ')||'Unclassified'}</td></tr>)}</tbody></table>
        <ul>{d.team.factors.map(f=><li key={f.name}>{signed(f.score)} · {f.reason}</li>)}</ul>
        <h4>Disruption and individual member loss</h4><p>Deltas are for the complete roster compared with the baseline. Negative values indicate lost utility.</p>
        <div style={{overflowX:'auto'}}><table><thead><tr><th>Scenario</th><th>Level</th><th>Regular Orders</th><th>Combat delta</th><th>Order economy delta</th><th>Structural delta</th><th>Funded / demand</th></tr></thead><tbody>{d.scenarios.map(s=><tr key={s.label}><th>{s.label}{s.disruption&&<small>{s.disruption}</small>}</th><td>{s.level}</td><td>{s.regular_orders}</td><td>{signed(s.combat_delta)}</td><td>{signed(s.economy_delta)}</td><td>{signed(s.structural_delta)}</td><td>{s.funded}/{s.demand}</td></tr>)}</tbody></table></div>
      </details>)}
      <h4>Assumptions</h4><ul>{report.baseline.assumptions.map(a=><li key={a}>{a}</li>)}</ul></>}
  </div>
}
