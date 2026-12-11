import {useState} from 'react'
import type {BudgetLimits, Roster, View} from './api'
import {words} from './display'
import {CollectionStatus} from './Collection'

export const budgetModes = [
  ['spend_points', 'Spend points'], ['spend_swc', 'Spend SWC'], ['free_points', 'Free points'],
  ['free_swc', 'Free SWC'], ['points_for_swc', 'Spend points to free SWC'], ['swc_for_points', 'Spend SWC to free points'],
]

export function AnalysisPanel({view, roster, budget, context, validate, advisor, collection, mission, library}: {
  view: View; roster: Roster; budget: (mode: string, amount: string, limits: BudgetLimits) => void
  context: (key: 'exposed_lieutenant' | 'expensive_primary', id: string) => void; validate: () => void; advisor: () => void
  collection: () => void
  mission: () => void; library: () => void
}) {
  const [mode, setMode] = useState(budgetModes[0][0])
  const [amount, setAmount] = useState('0')
  const [maxPoints, setMaxPoints] = useState('')
  const [maxSwc, setMaxSwc] = useState('')
  const [partial, setPartial] = useState(false)
  const {analysis, overview, draft} = view
  const resolve = (id: string) => roster.profiles[draft.troopers.find(item => item.id === id)?.profile_id || '']?.name || id
  const available = overview.coverage.filter(item => item.providers.length).length
  return <aside className="panel analysis-panel" aria-label="List analysis">
    <div className="panel-header"><div><div className="eyebrow">Field assessment</div><h2>List analysis</h2></div>
      <span className="panel-mark" aria-hidden="true">◫</span></div>
    <div className="analysis-content">
      <button className="wide primary" onClick={advisor}>Open tactical advisor</button>
      <button className="wide" onClick={mission}>Mission and game plan</button>
      <small>{words(draft.mission)} · {words(draft.game_plan)}</small>
      <button className="wide" onClick={library}>Open personal library</button>
      <button className="wide" onClick={collection}>Open miniature collection</button>
      {!!view.collection.required && <CollectionStatus value={view.collection} />}
      <details open><summary><span>Validation</span><span className={'dot ' + analysis.status} /></summary>
        <div className="section-body">
          {analysis.diagnostics.length ? analysis.diagnostics.map((issue, index) =>
            <p key={index} className={'diagnostic ' + issue.severity}>{issue.message}</p>) :
            <p className="muted">Valid under the supported rules.</p>}
          <button className="wide" onClick={validate}>Check complete list</button>
        </div>
      </details>
      <details open><summary><span>Tactical advice</span><span className="counter">{overview.advice.length}</span></summary>
        <div className="section-body">
          {overview.advice.map(item => <div key={item.rule_id} className="advice">
            <strong>{words(item.rule_id)}</strong><p>{item.explanation}</p>
            {!!item.existing_providers.length && <p>Existing provider · {item.existing_providers.map(resolve).join(', ')}</p>}
          </div>)}
          {!overview.advice.length && <p className="muted">No tactical rule currently calls for a change.</p>}
          <details className="context"><summary>Player context</summary>
            <label>Exposed Lieutenant <select value={draft.exposed_lieutenant || ''} onChange={event =>
              context('exposed_lieutenant', event.target.value)}>
              <option value="">Unspecified</option>{draft.troopers.filter(t => roster.profiles[t.profile_id]?.orders.LIEUTENANT)
                .map(t => <option key={t.id} value={t.id}>{resolve(t.id)}</option>)}
            </select></label>
            <label>Expensive primary attacker<select value={draft.expensive_primary || ''} onChange={event =>
              context('expensive_primary', event.target.value)}>
              <option value="">Unspecified</option>{draft.troopers.filter(t => roster.profiles[t.profile_id]?.slots)
                .map(t => <option key={t.id} value={t.id}>{resolve(t.id)}</option>)}
            </select></label>
          </details>
        </div>
      </details>
      <details><summary>Strengths and gaps</summary><div className="section-body">
        <strong>Covered</strong><p>{overview.coverage.filter(item => item.providers.length).map(item => item.label).join(' · ') || 'No providers yet.'}</p>
        <strong>Gaps</strong><p>{overview.coverage.filter(item => item.status === 'missing').map(item => item.label).join(' · ') || 'No gaps in the tracked categories.'}</p>
      </div></details>
      <details open><summary><span>Capability coverage</span><span className="counter">{available} / {overview.coverage.length}</span></summary>
        <div className="section-body coverage">
          {overview.coverage.map(item => <details key={item.label}>
            <summary><span>{item.label}</span><span className={'coverage-state ' + item.status} title={words(item.status)}>
              {item.providers.length ? String(item.providers.length) + (item.status === 'redundant' ? ' shared' : '') : words(item.status)}</span></summary>
            {!!item.providers.length && <p>{item.providers.map(resolve).join(' · ')}</p>}
          </details>)}
        </div>
      </details>
      <details><summary>Order economy</summary><div className="section-body">
        {analysis.groups.map(group => <div key={group.id}><strong>Group {group.id}</strong>
          <p>{group.flexible_regular} flexible Regular · {group.irregular} Irregular</p>
          {group.restricted.filter(item => item.kind !== 'irregular').map((item, index) =>
            <p key={index}>{item.quantity} {words(item.kind)} · {resolve(item.provider)}{item.condition && ' · ' + item.condition}</p>)}</div>)}
      </div></details>
      <details><summary>Fireteam efficiency</summary><div className="section-body">
        {analysis.teams.map(team => <div className="advice" key={team.id}><strong>FT{team.level}</strong>
          <p>{team.bonuses.join(' · ')}</p></div>)}
        {!analysis.teams.length && <p className="muted">No Fireteams formed.</p>}
      </div></details>
      <details open><summary>Budget adjustments</summary><form className="section-body budget" onSubmit={event => {
        event.preventDefault(); budget(mode, amount, {max_points: maxPoints || undefined, max_swc: maxSwc || undefined, include_partial: partial})
      }}>
        <label>Goal<select value={mode} onChange={event => setMode(event.target.value)}>
          {budgetModes.map(([value, title]) => <option value={value} key={value}>{title}</option>)}
        </select></label>
        <label>Minimum change<input type="number" step="0.5" min="0" value={amount} onChange={event => setAmount(event.target.value)} /></label>
        <details><summary>Adjustment limits</summary>
          <label>Maximum points swing<input type="number" min="0" max="300" placeholder="12" value={maxPoints} onChange={event => setMaxPoints(event.target.value)} /></label>
          <label>Maximum SWC swing<input type="number" min="0" max="10" step="0.5" placeholder="1.5" value={maxSwc} onChange={event => setMaxSwc(event.target.value)} /></label>
          <label className="check"><input type="checkbox" checked={partial} onChange={event => setPartial(event.target.checked)} /> Include partial adjustments</label>
        </details>
        <button type="submit" className="wide">Find curated swaps</button>
      </form></details>
    </div>
  </aside>
}
