import {useState} from 'react'
import {api} from './api'
import {OpponentTable, OpponentSettings} from './Opponent'
import type {OpponentSpec, OpponentReport} from './Opponent'
import {EconomyTable} from './OrderEconomy'
import type {Economy} from './OrderEconomy'
import {FireteamTable} from './FireteamTactics'
import type {TeamReport} from './FireteamTactics'
import type {Analysis, ArmyCodeExport, CollectionSummary, Draft, View} from './api'

type Scenario = {label: string; orders: number; attack_routes: number; scoring_routes: number; unmet_activations: number}
type Quality = {tactical: number; opponent_quality: number; opponent_plan: OpponentReport | null; fireteam_quality: number; fireteam_plan: TeamReport | null; order_economy: number; order_plan: Economy | null; combat: number; combat_primary: string | null; combat_secondary: string | null; resilience: number; mission: number; collection: number; total: number;
  personal: number; orders: number; attack_routes: number; scoring_routes: number; specialists: number;
  mission_name: string; objectives_covered: number; objectives_total: number; classified_covered: number;
  scenarios: Scenario[]; risks: string[]}
type Candidate = {draft: Draft; analysis: Analysis; collection: CollectionSummary; army: ArmyCodeExport;
  quality: Quality; delta: number; neighborhood: string; changes: string[];
  impact: {score: number; factors: {id: string; points: number; reason: string}[]; weaknesses: string[]; rule_effects: string[]}}
type Result = {baseline: Quality; baseline_analysis: Analysis; baseline_collection: CollectionSummary;
  candidates: Candidate[]; neighborhoods: number; evaluated: number; messages: string[];
  eligible_count: number; below_threshold_count: number; best_observed_delta: number | null}
type Request = {opponent: OpponentSpec | null; opponent_weight: number; expected_revision: number; expected_inventory_revision: string; points: number; min_points: number;
  swc: number; min_orders: number; group_only: boolean; keep_lieutenant: boolean; allow_tentative: boolean; count: number; neighborhoods: number; refill_attempts: number;
  min_gain: number; include_tradeoffs: boolean; seed: number; tactical_weight: number; resilience_weight: number; mission_weight: number; collection_weight: number}
const signed = (n: number) => (n > 0 ? '+' : '') + n.toFixed(2)
const fmt = (n: number) => n.toFixed(2)

export function Optimizer({view, save}: {view: View; save: (draft: Draft, request: Request) => Promise<void>}) {
  const [request, setRequest] = useState<Request>({
    opponent: null, opponent_weight: 1,
    expected_revision: view.draft.revision, expected_inventory_revision: view.collection.inventory_revision,
    points: 300, min_points: 295, swc: 6, min_orders: 10, group_only: false, keep_lieutenant: true, allow_tentative: false,
    min_gain: 5, include_tradeoffs: false, count: 4, neighborhoods: 8, refill_attempts: 2, seed: 42,
    tactical_weight: 1, resilience_weight: 1, mission_weight: 1, collection_weight: 1
  })
  const [result, setResult] = useState<Result | null>(null)
  const [usedRequest, setUsedRequest] = useState<Request | null>(null)
  const [index, setIndex] = useState(0)
  const [pending, setPending] = useState(false)
  const [error, setError] = useState('')
  const [copied, setCopied] = useState(false)
  const fields: {key: keyof Request; label: string; min: number; max: number; step?: number}[] = [
    {key: 'points', label: 'Points cap', min: 1, max: 300},
    {key: 'min_points', label: 'Minimum points', min: 0, max: request.points},
    {key: 'swc', label: 'Net SWC cap', min: 0, max: 6, step: .5},
    {key: 'min_orders', label: 'Minimum flexible Regular Orders', min: 0, max: 20},
    {key: 'min_gain', label: 'Minimum score improvement', min: 0, max: 1000, step: .25},
    {key: 'count', label: 'Alternatives', min: 1, max: 8},
    {key: 'neighborhoods', label: 'Replacement neighborhoods', min: 1, max: 16},
    {key: 'refill_attempts', label: 'Refill attempts per neighborhood', min: 1, max: 3},
    {key: 'seed', label: 'Seed', min: 0, max: 2147483647}
  ]
  const weights: {key: 'tactical_weight' | 'resilience_weight' | 'mission_weight' | 'collection_weight' | 'opponent_weight'; label: string}[] = [
    {key: 'tactical_weight', label: 'Tactical quality'}, {key: 'resilience_weight', label: 'Resilience'},
    {key: 'mission_weight', label: 'Mission suitability'}, {key: 'collection_weight', label: 'Miniature availability'}, ...(request.opponent ? [{key: 'opponent_weight' as const, label: 'Opponent matchup'}] : [])
  ]
  async function search() {
    setPending(true);setError('');setResult(null);setIndex(0);setCopied(false)
    try {
      const value = await api<Result>('/lists/' + view.id + '/optimize', 'POST', request)
      setResult(value);setUsedRequest(request)
    } catch (e) {setError(e instanceof Error ? e.message : 'Optimization failed.')}
    finally {setPending(false)}
  }
  async function saveCandidate(candidate: Candidate) {
    if (!usedRequest) return
    setPending(true);setError('')
    try {await save(candidate.draft, usedRequest)}
    catch (e) {setError(e instanceof Error ? e.message : 'Saving failed.')}
    finally {setPending(false)}
  }
  const candidate = result?.candidates[index]
  const rows = result ? [{name: 'Original', q: result.baseline, a: result.baseline_analysis, m: result.baseline_collection},
    ...result.candidates.map((c,i) => ({name: 'Alternative ' + (i + 1), q: c.quality, a: c.analysis, m: c.collection}))] : []
  return <div className="dialog-content">
    <p>Evaluate coordinated Fireteam and support replacements, point reallocation, and Combat Group redistribution.
      Locked purchases, linked components, protected capabilities and the current collection mode are retained.
      The original list is never overwritten.</p>
    <p>Mission: {view.draft.mission} · Collection: {view.draft.collection.mode}</p>
    <form onSubmit={e => {e.preventDefault();void search()}}>
      <div className="dialog-actions">{fields.map(f => <label key={f.key}>{f.label}
        <input type="number" required min={f.min} max={f.max} step={f.step || 1}
          value={Number(request[f.key])} onChange={e => setRequest({...request, [f.key]: +e.target.value})} /></label>)}</div>
      <label><input type="checkbox" checked={request.group_only} onChange={e=>setRequest({...request,group_only:e.target.checked})}/> Redistribute Combat Groups only (preserve all purchases and Fireteams)</label>
      <label><input type="checkbox" checked={request.keep_lieutenant}
        onChange={e => setRequest({...request, keep_lieutenant: e.target.checked})} /> Keep current Lieutenant and its connected block</label>
      <label><input type="checkbox" checked={request.allow_tentative}
        onChange={e => setRequest({...request, allow_tentative: e.target.checked})} /> Include audited tentative and conditional tactical configurations</label>
      <label><input type="checkbox" checked={request.include_tradeoffs}
        onChange={e => setRequest({...request, include_tradeoffs: e.target.checked})} /> Include marginal, tied or inferior alternatives for comparison</label>
      <OpponentSettings view={view} value={request.opponent} disabled={pending} onChange={opponent=>setRequest(r=>({...r,opponent}))}/>
      <h3>Ranking weights</h3><p>Relative heuristic weights (0 disables that dimension). Raw dimensions are not normalized win probabilities. The total includes the weighted dimensions, personal adjustment and a small points-utilization tiebreaker.</p>
      <div className="dialog-actions">{weights.map(w => <label key={w.key}>{w.label}
        <input type="number" required min={0} max={5} step={.25} value={request[w.key]}
          onChange={e => setRequest({...request, [w.key]: +e.target.value})} /></label>)}</div>
      <button className="primary" disabled={pending || request.min_points > request.points ||
        !weights.some(w => request[w.key] > 0)}>{pending ? 'Optimizing…' : 'Optimize complete list'}</button>
    </form>
    {error && <p role="alert">{error}</p>}
    {result && <section>
      <h3>Whole-list comparison</h3>
      <p>{result.neighborhoods} replacement neighborhoods · {result.evaluated} complete-list alternatives evaluated</p>
      <p>{result.eligible_count} meaningful alternatives · {result.below_threshold_count} below threshold
        {result.best_observed_delta !== null && ' · Best observed gain: ' + signed(result.best_observed_delta)}</p>
      {result.messages.map(m => <p key={m}>{m}</p>)}
      <div style={{overflowX: 'auto'}}><table>
        <thead><tr><th>List</th><th>Validation</th><th>Total score</th><th>Tactical</th><th>Combat (included)</th><th>Order economy (included)</th><th>Fireteam fit (included)</th>{result.baseline.opponent_plan && <th>Opponent fit (separate)</th>}<th>Resilience</th><th>Mission</th><th>Collection</th><th>Personal adjustment</th>
          <th>Points / net SWC</th><th>Orders</th><th>Attack / scoring routes</th><th>Exact / proxy / conditional / unresolved</th></tr></thead>
        <tbody>{rows.map((r,i) => <tr key={r.name}>
          <th>{i === 0 ? r.name : <button type="button" onClick={() => {setIndex(i-1);setCopied(false)}}>{r.name}</button>}</th>
          <td>{r.a.status === 'unverified' ? 'Provisional subset' : r.a.status}</td>
          <td>{fmt(r.q.total)} {i > 0 && '(' + signed(r.q.total-result.baseline.total) + ')'}</td>
          <td>{fmt(r.q.tactical)}</td><td>{fmt(r.q.combat)}</td><td>{fmt(r.q.order_economy)}</td><td>{fmt(r.q.fireteam_quality)}</td>{result.baseline.opponent_plan && <td>{fmt(r.q.opponent_quality)}</td>}<td>{fmt(r.q.resilience)}</td><td>{fmt(r.q.mission)}</td><td>{fmt(r.q.collection)}</td><td>{signed(r.q.personal)}</td>
          <td>{r.a.points} / {Number(r.a.swc_spent)-Number(r.a.swc_bonus)}</td><td>{r.q.orders}</td>
          <td>{r.q.attack_routes} / {r.q.scoring_routes}</td><td>{r.m.exact} / {r.m.proxies} / {r.m.conditional} / {r.m.missing}</td>
        </tr>)}</tbody>
      </table></div>
      {result.baseline.opponent_plan && <details><summary>Original opponent matchup</summary><OpponentTable report={result.baseline.opponent_plan}/></details>}
      {result.baseline.fireteam_plan && <details><summary>Original Fireteam fit</summary><FireteamTable report={result.baseline.fireteam_plan}/></details>}
      {result.baseline.order_plan && <details><summary>Original Order allocation</summary><EconomyTable economy={result.baseline.order_plan}/></details>}
      <details><summary>Original stress scenarios and risks</summary>
        <ul>{result.baseline.scenarios.map(s => <li key={s.label}>{s.label}: {s.orders} Orders, {s.attack_routes} attack, {s.scoring_routes} scoring routes, {s.unmet_activations} unfunded activations</li>)}</ul>
        <ul>{result.baseline.risks.map(r => <li key={r}>{r}</li>)}</ul>
      </details>
      {candidate && <section className="preview-detail">
        <h3>Alternative {index+1}: {candidate.neighborhood}</h3>
        <p>{signed(candidate.delta)} weighted score versus original · {candidate.delta > 0 && candidate.delta >= (usedRequest?.min_gain ?? 5) ? 'Meaningful improvement' : 'Comparison only — below threshold'}</p>
        <p>Mission: {candidate.quality.mission_name} · {candidate.quality.objectives_covered}/{candidate.quality.objectives_total} objective types covered
          · {candidate.quality.classified_covered} classified reference objectives covered · {candidate.quality.specialists} specialists</p>
        <p>Combat Groups: {candidate.analysis.groups.map(g => 'G'+g.id+': '+g.flexible_regular+' Regular / '+g.irregular+' Irregular').join(' · ')}</p>
        <p>Modelled combat contribution: {fmt(candidate.quality.combat)} (included in tactical score). Primary: {candidate.draft.troopers.find(t => t.id === candidate.quality.combat_primary)?.profile_id ?? 'None'} · Independent secondary: {candidate.draft.troopers.find(t => t.id === candidate.quality.combat_secondary)?.profile_id ?? 'None'}</p>
        {candidate.quality.opponent_plan && <details open><summary>Alternative opponent matchup</summary><OpponentTable report={candidate.quality.opponent_plan}/></details>}
        {candidate.quality.fireteam_plan && <details><summary>Alternative Fireteam fit</summary><FireteamTable report={candidate.quality.fireteam_plan}/></details>}
        {candidate.quality.order_plan && <details open><summary>Alternative Order allocation</summary><EconomyTable economy={candidate.quality.order_plan}/></details>}
        <h4>Coordinated changes</h4><ul>{candidate.changes.map((c,i) => <li key={i}>{c}</li>)}</ul>
        <h4>Stress tests</h4><ul>{candidate.quality.scenarios.map(s => {
          const before = result.baseline.scenarios.find(x => x.label === s.label)
          return <li key={s.label}>{s.label}: {s.orders} Orders, {s.attack_routes} attack routes, {s.scoring_routes} scoring routes
            {before && ' (original: '+before.orders+' / '+before.attack_routes+' / '+before.scoring_routes+')'}</li>
        })}</ul>
        <h4>Remaining weaknesses</h4><ul>{Array.from(new Set([...candidate.quality.risks, ...candidate.impact.weaknesses])).map(r => <li key={r}>{r}</li>)}</ul>
        <details><summary>Advisor factors and personal preference impact</summary>
          <p>Relative advisor score: {signed(candidate.impact.score)} (separate from the whole-list score)</p>
          <ul>{candidate.impact.factors.map((f,i) => <li key={i}>{signed(f.points)} · {f.reason}</li>)}</ul>
          {candidate.impact.rule_effects.map((r,i) => <p key={i}>{r}</p>)}
        </details>
        <div className="dialog-actions">
          <button type="button" disabled={pending} onClick={() => void saveCandidate(candidate)}>Save as new list</button>
          <button type="button" onClick={async () => {
            try {await navigator.clipboard.writeText(candidate.army.code);setCopied(true)}
            catch {setError('Clipboard unavailable; open the official Army link instead.')}
          }}>{copied ? 'Copied' : 'Copy Army code'}</button>
          <a href={candidate.army.url} target="_blank" rel="noopener noreferrer">Open in official Army</a>
        </div>
      </section>}
    </section>}
  </div>
}
