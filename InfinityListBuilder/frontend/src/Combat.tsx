import {useEffect, useState} from 'react'
import {api} from './api'
import type {View} from './api'

type Duel = {weapon: string; opponent_weapon: string; ps: number; ammo: string; save_attribute: string;
  saves_per_hit: number; chart_range_mod: number | null; distance: number; active: boolean;
  success_value: number; burst: number; special_dice: number; opponent_success_value: number; opponent_burst: number; opponent_special_dice: number;
  hit: number; wound: number; neutralize: number; incoming_wound: number; incoming_neutralize: number;
  expected_wounds: number; expected_orders: number | null}
type Fighter = {trooper_id: string; profile_id: string; name: string; group: number; domain: string;
  fireteam_level: number; bs: number; arm: number; bts: number; wounds: number; mimetism: number; msv: number; points: number; package_points: number; active_score: number; reactive_score: number;
  solo_active_score: number; efficiency: number; unmodelled: string[];
  modes: {name: string; ranges: (number | null)[]; ps: number; ammo: string; save_attribute: string; saves_per_hit: number; printed_burst: number}[];
  matchups: {target: string; target_bs: number; target_arm: number; target_bts: number; target_wounds: number; target_mimetism: number; active: Duel; reactive: Duel}[]}
type CombatReport = {fighters: Fighter[]; primary: string | null; secondary: string | null;
  score: number; unsupported_attackers: string[]; limitations: string[]}
const pct = (n: number) => (100*n).toFixed(1)+'%'
const fmt = (n: number) => n.toFixed(3)

export function Combat({view}: {view: View}) {
  const [report, setReport] = useState<CombatReport | null>(null)
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)
  const [distance, setDistance] = useState('')
  const [cover, setCover] = useState(true)
  const [enemyCover, setEnemyCover] = useState(true)
  const [selection, setSelection] = useState<string[]>([])
  const [sort, setSort] = useState<'active_score'|'reactive_score'|'efficiency'>('active_score')
  useEffect(() => {
    let cancelled = false
    const params = new URLSearchParams({cover: String(cover), opponent_cover: String(enemyCover)})
    if (distance) {
      const value = Number(distance)
      if (!Number.isInteger(value) || value < 1 || value > 96) {setPending(false); setReport(null); setError('Range must be a whole number from 1 to 96.'); return}
      params.set('distance', distance)
    }
    setPending(true); setError('')
    api<CombatReport>('/lists/'+view.id+'/combat?'+params.toString()).then(result => {
      if (!cancelled) {setReport(result); setSelection(old => {
        const valid = old.filter(id => result.fighters.some(f => f.trooper_id === id))
        return valid.length ? valid : [result.primary ?? result.fighters[0]?.trooper_id].filter((id): id is string => !!id)
      })}
    }).catch(e => {if (!cancelled) {setReport(null); setError(e instanceof Error ? e.message : 'Combat report failed.')}})
      .finally(() => {if (!cancelled) setPending(false)})
    return () => {cancelled = true}
  }, [view.id, view.draft.revision, distance, cover, enemyCover])

  const fighters = [...(report?.fighters ?? [])].sort((a,b) => b[sort]-a[sort] || a.trooper_id.localeCompare(b.trooper_id))
  const selected = selection.map(id => fighters.find(f => f.trooper_id===id)).filter((f): f is Fighter => !!f)
  const toggle = (id: string) => setSelection(old => old.includes(id) ? old.filter(x=>x!==id) : [...old.slice(-1),id])
  return <div className="dialog-content">
    <p>Compare supported single-target rolled BS attacks using three fictional target archetypes. Scores are a tactical heuristic, not a prediction of overall game success.</p>
    <div className="dialog-actions">
      <label>Range (inches; blank = archetype default)<input type="number" min={1} max={96} step={1}
        value={distance} onChange={e=>setDistance(e.target.value)} placeholder="12 / 30 / 20" /></label>
      <label><input type="checkbox" checked={cover} onChange={e=>setCover(e.target.checked)} /> Shooter in Partial Cover</label>
      <label><input type="checkbox" checked={enemyCover} onChange={e=>setEnemyCover(e.target.checked)} /> Opponent in Partial Cover</label>
      <label>Sort by <select value={sort} onChange={e=>setSort(e.target.value as typeof sort)}>
        <option value="active_score">Active quality</option><option value="reactive_score">ARO quality</option>
        <option value="efficiency">Active quality per package point</option>
      </select></label>
    </div>
    {error && <p role="alert">{error}</p>}
    {pending && <p>Calculating matchups…</p>}
    {report && !pending && <>
      <p>{distance || !cover || !enemyCover ? 'Custom-scenario contribution' : 'Default combat contribution (used by optimizer)'}: {fmt(report.score)} · Primary: {fighters.find(f=>f.trooper_id===report.primary)?.name ?? 'None modelled'}
        {' · Independent secondary: '}{fighters.find(f=>f.trooper_id===report.secondary)?.name ?? 'None modelled'}</p>
      <p>Select up to two fighters to compare. Package cost includes the whole linked team, not just its gunfighter.</p>
      <div style={{overflowX:'auto'}}><table><thead><tr>
        <th>Compare / profile</th><th>Group / FT</th><th>Points / package</th><th>Active</th><th>ARO</th><th>Solo active</th><th>Efficiency ×100</th>
      </tr></thead><tbody>{fighters.map(f=><tr key={f.trooper_id}>
        <th><label><input type="checkbox" checked={selection.includes(f.trooper_id)} onChange={()=>toggle(f.trooper_id)} /> {f.name} <small>{f.profile_id}</small></label></th>
        <td>{f.group} / {f.fireteam_level}</td><td>{f.points} / {f.package_points}</td>
        <td>{fmt(f.active_score)}</td><td>{fmt(f.reactive_score)}</td><td>{fmt(f.solo_active_score)}</td><td>{fmt(f.efficiency)}</td>
      </tr>)}</tbody></table></div>
      {!fighters.length && <p>No supported rolled weapons in this list.</p>}
      {selected.map(f=><section key={f.trooper_id} className="preview-detail">
        <h3>{f.name} — {f.profile_id}</h3>
        <p>BS{f.bs} · ARM{f.arm} / BTS{f.bts} · {f.wounds} VITA/STR · Mimetism {f.mimetism ? '-'+f.mimetism : 'none'} · MSV {f.msv || 'none'}</p>
        <p>Fireteam level {f.fireteam_level}; active utility change versus solo: {fmt(f.active_score-f.solo_active_score)}.</p>
        <div style={{overflowX:'auto'}}><table><thead><tr><th>Opponent / range</th><th>Turn</th><th>Weapon mode</th><th>SV / B / SD (own vs enemy)</th>
          <th>Hit</th><th>Inflict ≥1 wound</th><th>Exhaust VITA/STR</th><th>Receive ≥1 wound</th><th>Own VITA/STR exhausted</th><th>Expected wounds</th><th>Orders*</th>
        </tr></thead><tbody>{f.matchups.flatMap(m=>[m.active,m.reactive].map(d=><tr key={m.target+String(d.active)}>
          <th>{m.target} / {d.distance}" <small>BS{m.target_bs} ARM{m.target_arm}/BTS{m.target_bts} · {m.target_wounds} VITA/STR · Mim {m.target_mimetism ? "-"+m.target_mimetism : "none"}</small></th><td>{d.active?'Active':'ARO'}</td><td>{d.weapon}<small> vs {d.opponent_weapon}</small><small>PS {d.ps} · {d.ammo} · {d.save_attribute} ×{d.saves_per_hit}</small></td>
          <td>{d.success_value} / {d.burst} / {d.special_dice}<small>vs {d.opponent_success_value} / {d.opponent_burst} / {d.opponent_special_dice}</small></td><td>{pct(d.hit)}</td><td>{pct(d.wound)}</td>
          <td>{pct(d.neutralize)}</td><td>{pct(d.incoming_wound)}</td><td>{pct(d.incoming_neutralize)}</td><td>{fmt(d.expected_wounds)}</td><td>{d.expected_orders?.toFixed(2) ?? '—'}</td>
        </tr>))}</tbody></table></div>
        <details><summary>Weapon range bands and printed profiles</summary><div style={{overflowX:'auto'}}><table><thead><tr>
          <th>Mode</th>{[8,16,24,32,40,48,96].map(n=><th key={n}>≤{n}"</th>)}<th>PS / B</th><th>Ammunition / saves</th>
        </tr></thead><tbody>{f.modes.map((m,i)=><tr key={m.name+i}><th>{m.name}</th>{m.ranges.map((n,j)=><td key={j}>{n === null ? '—' : n>0 ? '+'+n : n}</td>)}
          <td>{m.ps} / {m.printed_burst}</td><td>{m.ammo} · {m.save_attribute} ×{m.saves_per_hit}</td>
        </tr>)}</tbody></table></div><p>Printed Burst before profile and Fireteam modifiers; range values before X Visor.</p></details>
        {f.unmodelled.length>0 && <details><summary>Unmodelled weapon modes / modifiers</summary><p>{f.unmodelled.join(' · ')}</p></details>}
      </section>)}
      {report.unsupported_attackers.length>0 && <p>Assigned attack providers without supported weapon modes: {report.unsupported_attackers.join(', ')}</p>}
      <h3>Assumptions and limitations</h3><ul>{report.limitations.map(s=><li key={s}>{s}</li>)}</ul>
      <p>* Expected repeated exchanges to exhaust printed VITA/STR, ignoring retaliation; not an actual Order budget or guaranteed outcome.</p>
    </>}
  </div>
}
