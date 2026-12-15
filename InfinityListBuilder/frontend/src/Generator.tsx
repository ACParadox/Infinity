import {useState} from 'react'
import {api} from './api'
import type {Analysis, ArmyCodeExport, CollectionMode, CollectionSummary, Draft, Roster, View} from './api'

type Candidate = {draft: Draft; analysis: Analysis; collection: CollectionSummary; army: ArmyCodeExport;
  regular_orders: number; score: number; strategy: string; strengths: string[]; weaknesses: string[]}
type Result = {candidates: Candidate[]; attempts: number; evaluated: number; messages: string[]}

export function Generator({view, roster, save}: {view: View; roster: Roster; save: (draft: Draft, empty: boolean, allowTentative: boolean) => Promise<void>}) {
  const [empty, setEmpty] = useState(false)
  const [points, setPoints] = useState(300)
  const [minimum, setMinimum] = useState(295)
  const [swc, setSwc] = useState(6)
  const [orders, setOrders] = useState(10)
  const [count, setCount] = useState(3)
  const [seed, setSeed] = useState(42)
  const [attempts, setAttempts] = useState(16)
  const [mode, setMode] = useState<CollectionMode>(view.draft.collection.mode)
  const [tentative, setTentative] = useState(false)
  const [conditional, setConditional] = useState(view.draft.collection.allow_conditional)
  const [lieutenant, setLieutenant] = useState('')
  const [unit, setUnit] = useState('')
  const [mandatory, setMandatory] = useState<Record<string, number>>({})
  const [requiredProfile, setRequiredProfile] = useState('')
  const [profiles, setProfiles] = useState<Record<string, number>>({})
  const [result, setResult] = useState<Result | null>(null)
  const [resultEmpty, setResultEmpty] = useState(false)
  const [resultTentative, setResultTentative] = useState(false)
  const [pending, setPending] = useState(false)
  const [error, setError] = useState('')
  const [copied, setCopied] = useState('')
  const paid = Object.values(roster.profiles).filter(p => p.slots > 0)
  const units = Object.values(roster.units).filter(u => paid.some(p => p.unit_id === u.id))
    .sort((a,b) => a.name.localeCompare(b.name))
  const sorted = [...paid].sort((a,b) => a.name.localeCompare(b.name) || a.points - b.points)
  const label = (p: typeof paid[number]) => {
    const gear = [...p.option_weapons, ...p.option_equipment, ...p.option_skills].map(i => i.name).filter(Boolean).join(', ')
    return p.name + (gear ? ' — ' + gear : '') + ' (' + p.points + '/' + p.swc + '; ' + p.id + ')'
  }
  async function generate() {
    setPending(true); setError(''); setResult(null); setCopied('')
    try {
      setResultEmpty(empty); setResultTentative(tentative)
      setResult(await api<Result>('/lists/' + view.id + '/generate', 'POST', {
        expected_revision: view.draft.revision, expected_inventory_revision: view.collection.inventory_revision,
        empty, points, min_points: minimum, swc, min_orders: orders, count, seed, attempts,
        lieutenant: lieutenant || null, mandatory_units: mandatory, mandatory_profiles: profiles,
        collection_mode: mode, allow_conditional: conditional, allow_tentative: tentative
      }))
    } catch (e) {setError(e instanceof Error ? e.message : 'Generation failed.')}
    finally {setPending(false)}
  }
  async function saveCandidate(draft: Draft) {
    setPending(true); setError('')
    try {await save(draft, resultEmpty, resultTentative)}
    catch (e) {setError(e instanceof Error ? e.message : 'Saving failed.')}
    finally {setPending(false)}
  }
  return <div className="dialog-content">
    <p>Generate locally validated alternatives using exact roster profiles and approved curated packages.
      Extending retains every existing purchase, Fireteam and populated block. Nothing changes until you save a candidate as a new list.</p>
    <form onSubmit={e => {e.preventDefault(); void generate()}}>
      <label>Starting roster<select value={empty ? 'empty' : 'extend'} onChange={e => setEmpty(e.target.value === 'empty')}>
        <option value="extend">Extend current list (preserve all selections)</option>
        <option value="empty">Start from empty (ignore current purchases and locks)</option>
      </select></label>
      {empty && <p>Empty mode creates a separate candidate; existing locked selections stay in the original list only.</p>}
      <div className="dialog-actions">
        <label>Points cap<input type="number" min={1} max={300} value={points} onChange={e => setPoints(+e.target.value)} /></label>
        <label>Minimum points<input type="number" min={0} max={points} value={minimum} onChange={e => setMinimum(+e.target.value)} /></label>
        <label>Net SWC cap<input type="number" min={0} max={6} step={.5} value={swc} onChange={e => setSwc(+e.target.value)} /></label>
        <label>Minimum flexible Regular Orders<input type="number" min={0} max={20} value={orders} onChange={e => setOrders(+e.target.value)} /></label>
      </div>
      <label>Lieutenant<select value={lieutenant} onChange={e => setLieutenant(e.target.value)}>
        <option value="">Any legal Lieutenant</option>{sorted.filter(p => p.orders.LIEUTENANT).map(p => <option key={p.id} value={p.id}>{label(p)}</option>)}
      </select></label>
      <label>Mandatory unit<select value={unit} onChange={e => setUnit(e.target.value)}>
        <option value="">Select unit</option>{units.map(u => <option key={u.id} value={u.id}>{u.name}</option>)}
      </select></label>
      <button type="button" disabled={!unit} onClick={() => {setMandatory({...mandatory, [unit]: Math.min(15, (mandatory[unit] || 0) + 1)});setUnit('')}}>Add unit</button>
      {Object.entries(mandatory).map(([id,n]) => <div key={id}>{roster.units[+id]?.name} × {n}
        <button type="button" onClick={() => {const next = {...mandatory}; if (n > 1) next[id]--; else delete next[id];setMandatory(next)}}>Remove one</button></div>)}
      <label>Mandatory exact profile<select value={requiredProfile} onChange={e => setRequiredProfile(e.target.value)}>
        <option value="">Select profile</option>{sorted.map(p => <option key={p.id} value={p.id}>{label(p)}</option>)}
      </select></label>
      <button type="button" disabled={!requiredProfile} onClick={() => {setProfiles({...profiles, [requiredProfile]: Math.min(15, (profiles[requiredProfile] || 0) + 1)});setRequiredProfile('')}}>Add profile</button>
      {Object.entries(profiles).map(([id,n]) => <div key={id}>{label(roster.profiles[id])} × {n}
        <button type="button" onClick={() => {const next = {...profiles};if (n > 1) next[id]--;else delete next[id];setProfiles(next)}}>Remove one</button></div>)}
      <label>Collection mode<select value={mode} onChange={e => setMode(e.target.value as CollectionMode)}>
        <option value="unrestricted">Unrestricted</option><option value="owned-only">Owned only</option>
        <option value="approved-proxy">Owned or approved proxy</option>
      </select></label>
      <label><input type="checkbox" checked={conditional} onChange={e => setConditional(e.target.checked)} /> Allow approved conditional proxies</label>
      <label><input type="checkbox" checked={tentative} onChange={e => setTentative(e.target.checked)} /> Include audited tentative and conditional tactical configurations</label>
      <div className="dialog-actions">
        <label>Candidates<input type="number" min={1} max={6} value={count} onChange={e => setCount(+e.target.value)} /></label>
        <label>Search attempts<input type="number" min={1} max={32} value={attempts} onChange={e => setAttempts(+e.target.value)} /></label>
        <label>Seed<input type="number" min={0} max={2147483647} value={seed} onChange={e => setSeed(+e.target.value)} /></label>
      </div>
      <button className="primary" disabled={pending || minimum > points} type="submit">{pending ? 'Working…' : 'Generate lists'}</button>
    </form>
    {error && <p role="alert">{error}</p>}
    {result && <section>
      <h3>{result.candidates.length} candidate lists</h3>
      <p>{result.attempts} attempts · {result.evaluated} evaluated edits</p>
      {result.messages.map(m => <p key={m}>{m}</p>)}
      {result.candidates.map(c => <section key={c.army.code} className="preview-detail">
        <h3>{c.draft.name}</h3>
        <p>Validation: {c.analysis.status === 'unverified' ? 'Provisional roster — supported purchase checks passed' : c.analysis.status}</p>
        <p>{c.analysis.points} points · {c.analysis.swc_spent} SWC spent / {c.analysis.swc_bonus} bonus · {c.regular_orders} flexible Regular Orders · {c.analysis.slots} slots</p>
        <p>{c.collection.exact} exact models · {c.collection.proxies} proxies · {c.collection.conditional} conditional · {c.collection.missing} unresolved</p>
        <p>Combat Groups: {c.analysis.groups.map(g => 'G' + g.id + ': ' + g.flexible_regular + ' regular / ' + g.irregular + ' irregular').join(' · ')}</p>
        <details><summary>Roster and Fireteams</summary>
          {c.draft.groups.map(g => <div key={g.id}><h4>Group {g.id}</h4><ul>{c.draft.troopers.filter(t => t.group === g.id).map(t =>
            <li key={t.id}>{roster.profiles[t.profile_id] ? label(roster.profiles[t.profile_id]) : t.profile_id}{t.locked ? ' (locked)' : ''}</li>)}</ul></div>)}
          {c.draft.teams.map(t => <p key={t.id}>{t.formation}: {t.member_ids.map(id => roster.profiles[c.draft.troopers.find(x => x.id === id)?.profile_id || '']?.name || id).join(', ')}</p>)}
        </details>
        <details open><summary>Strengths and weaknesses</summary>
          <h4>Strengths</h4><ul>{c.strengths.map(s => <li key={s}>{s}</li>)}</ul>
          <h4>Weaknesses</h4><ul>{c.weaknesses.map(s => <li key={s}>{s}</li>)}</ul>
        </details>
        <div className="dialog-actions">
          <button type="button" disabled={pending} onClick={() => void saveCandidate(c.draft)}>Save as new list</button>
          <button type="button" onClick={async () => {
            try {await navigator.clipboard.writeText(c.army.code);setCopied(c.army.code)}
            catch {setError('Clipboard unavailable; open the official Army link instead.')}
          }}>{copied === c.army.code ? 'Copied' : 'Copy Army code'}</button>
          <a href={c.army.url} target="_blank" rel="noopener noreferrer">Open in official Army</a>
        </div>
      </section>)}
    </section>}
  </div>
}
