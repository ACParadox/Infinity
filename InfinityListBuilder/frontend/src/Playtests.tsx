import {useEffect,useState} from 'react'
import {api} from './api'
import type {View,LibraryState,Roster} from './api'

type Rating='effective'|'mixed'|'struggled'
type Feedback={played_on:string;opponent:string;initiative:'first'|'second'|'unknown';own_score:number;enemy_score:number;notes:string;gaps:string[];troopers:Record<string,Rating>;fireteams:Record<string,Rating>}
type PlayedRoster={name:string;revision:number;army_id:number;mission:string;snapshot_revision:string;mission_revision:string|null;troopers:{id:string;profile_id:string;group:number}[];teams:{id:string;family_id:string;formation:string;member_ids:string[]}[]}
type Game={id:string;list_id:string;recorded_at:string;roster:PlayedRoster;army_name:string;mission_name:string;profile_names:Record<string,string>;team_names:Record<string,string>;validation:string;points:number;regular_orders:number;feedback:Feedback}
type Observation={key:string;name:string;games:number;effective:number;mixed:number;struggled:number}
type Report={scope:string;enabled:boolean;total_games:number;eligible_games:number;excluded_games:number;wins:number;draws:number;losses:number;average_score:number|null;average_enemy_score:number|null;
  signals:{gap:string;metric:string;label:string;games:number;total_games:number;weight:number;active:boolean;reason:string}[];profiles:Observation[];fireteams:Observation[];assumptions:string[]}
type Data={report:Report;games:Game[];library_revision:number;gaps:Record<string,string>}
const today=()=>{const d=new Date();return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
const initial=():Feedback=>({played_on:today(),opponent:'',initiative:'unknown',own_score:0,enemy_score:0,notes:'',gaps:[],troopers:{},fireteams:{}})
const toggle=(items:string[],id:string)=>items.includes(id)?items.filter(k=>k!==id):[...items,id]

function ObservationTable({rows}:{rows:Observation[]}) {
  return <table><thead><tr><th>Profile / composition</th><th>Games rated</th><th>Effective</th><th>Mixed</th><th>Struggled</th></tr></thead>
    <tbody>{rows.map(r=><tr key={r.key}><th>{r.name}<small>{r.key}</small></th><td>{r.games}</td><td>{r.effective}</td><td>{r.mixed}</td><td>{r.struggled}</td></tr>)}</tbody></table>
}

export function Playtests({view,changed,currentRoster}:{view:View;currentRoster:Roster;changed:(state:LibraryState)=>Promise<void>}) {
  const [data,setData]=useState<Data|null>(null)
  const [feedback,setFeedback]=useState<Feedback>(initial)
  const [editing,setEditing]=useState<Game|null>(null)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [notice,setNotice]=useState('')
  const [remove,setRemove]=useState<string|null>(null)
  const [allMissions,setAllMissions]=useState(false)
  const path='/lists/'+view.id+'/playtests'
  async function load(){setData(await api<Data>(path))}
  useEffect(()=>{
    let cancelled=false
    api<Data>(path).then(r=>{if(!cancelled)setData(r)}).catch(e=>{if(!cancelled)setError(e instanceof Error?e.message:'Load failed.')})
    return()=>{cancelled=true}
  },[view.id,view.draft.revision])
  async function run(action:()=>Promise<LibraryState>,message:string){
    setBusy(true);setError('');setNotice('')
    try{const state=await action();await changed(state);await load();setNotice(message);return true}
    catch(e){setError(e instanceof Error?e.message:'Request failed.');return false}
    finally{setBusy(false)}
  }
  const roster=editing?.roster??view.draft
  const setRating=(kind:'troopers'|'fireteams',id:string,rating:string)=>{
    const ratings={...feedback[kind]}
    if(rating)ratings[id]=rating as Rating;else delete ratings[id]
    setFeedback({...feedback,[kind]:ratings})
  }
  const select=(kind:'troopers'|'fireteams',id:string)=><select aria-label={'Feedback for '+id} value={feedback[kind][id]??''} onChange={e=>setRating(kind,id,e.target.value)}>
    <option value="">Not assessed</option><option value="effective">Effective</option><option value="mixed">Mixed</option><option value="struggled">Struggled</option></select>
  async function save(){
    if(!data)return
    const revision=data.library_revision
    const success=await run(()=>editing?api<LibraryState>('/library/playtests/'+editing.id,'PUT',{expected_library_revision:revision,feedback})
      :api<LibraryState>(path,'POST',{expected_revision:view.draft.revision,expected_library_revision:revision,feedback}),editing?'Historical feedback corrected.':'Played roster and result recorded.')
    if(success){setEditing(null);setFeedback(initial())}
  }
  const r=data?.report
  return <div className="dialog-content">
    <p>Record actual games with the exact roster you played. The historical copy is independent of future list edits and deletion. Learning is optional and uses only recurring explicitly reported gaps.</p>
    {error&&<p role="alert">{error}</p>}{notice&&<p role="status">{notice}</p>}
    {!data&&<p>Loading playtest history…</p>}
    {data&&r&&<>
      <h3>Current army / mission evidence</h3>
      <p>{r.scope} · {r.eligible_games} comparable games · {r.excluded_games} excluded historical games · {r.wins} wins / {r.draws} draws / {r.losses} losses</p>
      <p>Average score: {r.average_score??'—'} vs {r.average_enemy_score??'—'} (descriptive only).</p>
      <label><input type="checkbox" checked={r.enabled} disabled={busy} onChange={e=>void run(()=>api<LibraryState>(path+'/learning','PUT',{expected_revision:view.draft.revision,expected_library_revision:data.library_revision,enabled:e.target.checked}),'Learning setting saved.')}/> Enable bounded learning for this army and mission</label>
      <h4>Recurring tactical gaps</h4>
      {r.signals.length===0?<p>No recorded gap evidence in comparable games.</p>:<table><thead><tr><th>Gap</th><th>Reported games</th><th>Weight</th><th>Status</th></tr></thead><tbody>{r.signals.map(s=><tr key={s.gap}><th>{s.label}</th><td>{s.games}/{s.total_games}</td><td>{s.weight.toFixed(2)}</td><td>{s.active?'Active':'Inactive'} · {s.reason}</td></tr>)}</tbody></table>}
      <details><summary>Exact profile observations ({r.profiles.length})</summary><ObservationTable rows={r.profiles}/></details>
      <details><summary>Exact Fireteam composition observations ({r.fireteams.length})</summary><ObservationTable rows={r.fireteams}/></details>
      <details><summary>Learning safeguards</summary><ul>{r.assumptions.map((a,i)=><li key={i}>{a}</li>)}</ul></details>
      <h3>{editing?'Correct historical feedback':'Record a completed game'}</h3>
      <p>{editing?editing.roster.name+' · recorded revision '+editing.roster.revision:view.draft.name+' · current revision '+view.draft.revision} · {roster.mission}. {editing?'The historical roster cannot be changed.':'Ensure this is the roster actually played.'}</p>
      <form onSubmit={e=>{e.preventDefault();void save()}}>
      <fieldset disabled={busy}>
        <label>Date played<input type="date" required value={feedback.played_on} onChange={e=>setFeedback({...feedback,played_on:e.target.value})}/></label>
        <label>Opponent / faction (optional)<input maxLength={120} value={feedback.opponent} onChange={e=>setFeedback({...feedback,opponent:e.target.value})}/></label>
        <label>Initiative<select value={feedback.initiative} onChange={e=>setFeedback({...feedback,initiative:e.target.value as Feedback['initiative']})}><option value="unknown">Not recorded</option><option value="first">First</option><option value="second">Second</option></select></label>
        <div className="dialog-actions"><label>Your objective score<input type="number" required min={0} max={100} step={1} value={feedback.own_score} onChange={e=>setFeedback({...feedback,own_score:+e.target.value})}/></label>
          <label>Opponent objective score<input type="number" required min={0} max={100} step={1} value={feedback.enemy_score} onChange={e=>setFeedback({...feedback,enemy_score:+e.target.value})}/></label></div>
        <p>Score-based result: {feedback.own_score>feedback.enemy_score?'Win':feedback.own_score<feedback.enemy_score?'Loss':'Draw'}. Scenario tiebreakers are not inferred.</p>
        <label>Observations and lessons<textarea rows={4} maxLength={6000} value={feedback.notes} onChange={e=>setFeedback({...feedback,notes:e.target.value})}/></label>
        <details open><summary>Observed tactical gaps (optional)</summary>{Object.entries(data.gaps).map(([k,label])=><label key={k}><input type="checkbox" checked={feedback.gaps.includes(k)} onChange={()=>setFeedback({...feedback,gaps:toggle(feedback.gaps,k)})}/>{label}</label>)}</details>
        <details><summary>Trooper observations (optional)</summary><table><thead><tr><th>Played purchase</th><th>Observation</th></tr></thead><tbody>{roster.troopers.map(t=><tr key={t.id}><th>G{t.group} · {editing?.profile_names[t.profile_id]??currentRoster.profiles[t.profile_id]?.name??t.profile_id}<small>{t.id}</small></th><td>{select('troopers',t.id)}</td></tr>)}</tbody></table></details>
        <details><summary>Fireteam observations (optional)</summary><table><thead><tr><th>Played Fireteam</th><th>Observation</th></tr></thead><tbody>{roster.teams.map(t=><tr key={t.id}><th>{editing?.team_names[t.id]??currentRoster.teams[t.family_id]?.name??t.family_id} · {t.formation}<small>{t.member_ids.join(', ')}</small></th><td>{select('fireteams',t.id)}</td></tr>)}</tbody></table></details>
        <button className="primary" type="submit">{editing?'Save correction':'Record game'}</button>
        {editing&&<button type="button" onClick={()=>{setEditing(null);setFeedback(initial())}}>Cancel correction</button>}
      </fieldset></form>
      <h3>Recorded games</h3>
      <label><input type="checkbox" checked={allMissions} onChange={e=>setAllMissions(e.target.checked)}/> Include all missions for this army</label>
      {data.games.filter(g=>allMissions||g.roster.mission===view.draft.mission).map(g=><details key={g.id}><summary>{g.feedback.played_on} · {g.feedback.own_score}–{g.feedback.enemy_score} · {g.roster.name||'Untitled'} · {g.mission_name}</summary>
        <p>{g.feedback.opponent||'Opponent not recorded'} · {g.points} pts · {g.regular_orders} Regular Orders · roster r{g.roster.revision} · {g.validation}</p>
        <p>{g.feedback.notes}</p><p>Gaps: {g.feedback.gaps.map(k=>data.gaps[k]??k).join(', ')||'None reported'}</p>
        <p>Frozen snapshot: {g.roster.snapshot_revision}; mission revision: {g.roster.mission_revision??'unspecified'}.</p>
        <button disabled={busy} onClick={()=>{setEditing(g);setFeedback(g.feedback);setRemove(null)}}>Correct feedback</button>
        {remove===g.id?<><p>Delete this recorded result? The original army list is unaffected.</p><button disabled={busy} onClick={()=>void run(()=>api<LibraryState>('/library/playtests/'+g.id+'?expected_library_revision='+data.library_revision,'DELETE'),'Game removed.').then(ok=>{if(ok){setRemove(null);if(editing?.id===g.id){setEditing(null);setFeedback(initial())}}})}>Confirm deletion</button><button onClick={()=>setRemove(null)}>Cancel</button></>:<button disabled={busy} onClick={()=>setRemove(g.id)}>Delete result</button>}
      </details>)}
      <p>Records are included in the personal-library JSON export. No external service or training process is used.</p>
    </>}
  </div>
}
