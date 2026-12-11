import {useEffect, useState} from 'react'
import {api, query} from './api'
import type {GameNote, MissionComparison, MissionIndex, MissionReport, MissionView, ObjectiveCoverage, PlanUpdate,
  Preferences, Roster, Saved, View} from './api'
import {collectionModes} from './Collection'
import {exactProfile, words} from './display'

const noteSections = ['Primary attack', 'Backup attack', 'First turn', 'Defense', 'Mission scoring', 'Pieces to preserve',
  'Late-game scoring', 'Weaknesses', 'Deliberate omissions', 'General']
const preferenceFields = [
  ['primary_profiles', 'Preferred primary profile IDs'], ['secondary_profiles', 'Preferred backup profile IDs'],
  ['command_profiles', 'Preferred command profile IDs'], ['favored_categories', 'Favored block categories'],
  ['favored_configurations', 'Favored configuration IDs'], ['unwanted_configurations', 'Unwanted configuration IDs'],
  ['protection', 'Protected capability IDs'], ['omissions', 'Deliberate omission IDs'],
] as const

export function Weights({capabilities, weights, update}: {capabilities: Record<string, string>; weights: Record<string, number>
  update: (settings: Record<string, number>) => void}) {
  const [capability, setCapability] = useState('')
  return <div className="planning-fields">
    {Object.entries(weights).map(([key, value]) => <div key={key} className="inline-controls">
      <label>{capabilities[key] || key}<input type="number" min="-8" max="8" step="0.5" value={value}
        onChange={event => update({...weights, [key]: Math.max(-8, Math.min(8, Number(event.target.value)))})} /></label>
      <button type="button" onClick={() => update(Object.fromEntries(Object.entries(weights).filter(([existing]) => existing !== key)))}>
        Remove weight</button>
    </div>)}
    <div className="inline-controls">
      <label>Capability priority<select aria-label="Capability priority" value={capability} onChange={event => setCapability(event.target.value)}>
        <option value="">Choose capability</option>{Object.entries(capabilities).filter(([key]) => !(key in weights))
          .map(([key, label]) => <option key={key} value={key}>{label} ({key})</option>)}
      </select></label>
      <button type="button" disabled={!capability} onClick={() => {update({...weights, [capability]: 1}); setCapability('')}}>Add weight</button>
    </div>
  </div>
}

export function PreferencesEditor({value, update, index, roster}: {value: Preferences; update: (value: Preferences) => void
  index: MissionIndex; roster: Roster}) {
  return <div className="planning-fields">
    <Weights capabilities={index.capabilities} weights={value.weights || {}} update={weights => update({...value, weights})} />
    <div className="advisor-controls">
      <label>Preferred Fireteam size<select value={value.fireteam_size || ''} onChange={event =>
        update({...value, fireteam_size: Number(event.target.value) || null})}><option value="">Inherit</option>
        {[2, 3, 4, 5].map(size => <option key={size}>{size}</option>)}</select></label>
      <label>Attack organization<select value={value.organization || ''} onChange={event =>
        update({...value, organization: (event.target.value || null) as Preferences['organization']})}>
        <option value="">Inherit</option><option value="either">Either</option><option value="independent">Independent</option>
        <option value="linked">Linked</option></select></label>
      <label>Collection mode preference<select value={value.collection_mode || ''} onChange={event =>
        update({...value, collection_mode: (event.target.value || null) as Preferences['collection_mode']})}>
        <option value="">Inherit</option>{Object.entries(collectionModes).map(([key, title]) =>
          <option key={key} value={key}>{title}</option>)}</select></label>
    </div>
    <details><summary>Exact profile, configuration and role preferences</summary>
      <p>Use comma-separated IDs. An empty override clears an inherited list.</p>
      <div className="advisor-controls">
        {preferenceFields.map(([key, label]) => <label key={key}>{label}
          <input key={key + (value[key] === null || value[key] === undefined ? 'inherit' : 'value')}
            defaultValue={value[key]?.join(', ') || ''} placeholder={value[key] == null ? 'Inherit' : ''}
            onBlur={event => {if (event.target.value || value[key] != null) update({...value,
              [key]: event.target.value.split(',').map(item => item.trim()).filter(Boolean)})}} />
          {value[key] != null && <button type="button" onClick={() => update({...value, [key]: null})}>Inherit</button>}
        </label>)}
      </div>
      <details><summary>Look up exact profile IDs</summary>
        <select aria-label="Profile ID reference" onChange={event => {void navigator.clipboard?.writeText(event.target.value)}}>
          <option value="">Choose a profile to copy its ID</option>{Object.values(roster.profiles).filter(p => p.slots).map(item =>
            <option key={item.id} value={item.id}>{exactProfile(item)} ({item.id})</option>)}
        </select>
      </details>
      <div className="advisor-controls">{['primary_gunfighter', 'secondary_gunfighter', 'specialist', 'command', 'aro', 'recovery'].map(role =>
        <label key={role}>{words(role)} Combat Group<select value={value.group_roles?.[role] || ''} onChange={event => {
          const groups = {...value.group_roles}
          if (!event.target.value) delete groups[role]
          else groups[role] = Number(event.target.value) as 1 | 2
          update({...value, group_roles: groups})
        }}><option value="">Inherit</option><option value="1">Group 1</option><option value="2">Group 2</option></select></label>)}</div>
    </details>
  </div>
}

function CoverageDetail({value}: {value: ObjectiveCoverage}) {
  return <details className="advisor-coverage"><summary>{value.objective.name} · {words(value.status)} · {value.domains} independent domains</summary>
    <p>{value.objective.description} {value.objective.points.length > 0 && value.objective.points.join(' / ') + ' OP · '}
      {value.objective.timing}</p>
    <p>Requirements · {value.objective.any_of.map(branch => branch.join(' + ')).join(' or ')}</p>
    {value.objective.condition && <p>{value.objective.condition}</p>}
    {value.providers.map(r => <div className="advisor-provider" key={r.id}>
      <strong>{r.name} · Group {r.group}{value.objective.trait && r.traits.includes(value.objective.trait) && ' · Relevant tactical trait'}</strong>
      <p>{r.profile} · {r.flexible_orders} flexible Regular Orders in group · {r.traits.join(', ') || 'Standard deployment'}</p>
      {!!r.evidence.length && <p>{r.evidence.join(', ')}</p>}
      {r.dependencies.map(item => <p key={item}>{item}</p>)}
    </div>)}
    {!!value.unknown.length && <p>Eligibility unknown · {value.unknown.map(r => `${r.name} (${r.profile})`).join(', ')}</p>}
    {!value.providers.length && !value.unknown.length && <p>No purchased profile meets the recorded requirements.</p>}
  </details>
}

function MissionSummary({report}: {report: MissionReport}) {
  return <>
    {report.warning && <p role="alert" className="collection-warning">{report.warning}</p>}
    {report.mission && <>
      <p><strong>{report.mission.name}</strong> · {report.mission.category === 'introductory' ? 'Repository introductory scenario' : 'Tactical planning preset'}</p>
      <p>{report.specialist_routes} independent Specialist routes · {report.mobile_routes} mobile · {report.zone_routes} zone-contesting domains</p>
      {report.tactics.map(item => <p key={item}>{item}</p>)}
      {report.objectives.map(item => <CoverageDetail value={item} key={item.objective.id} />)}
      <details><summary>Deployment, rules and source</summary>{[
        ...report.mission.deployment, ...report.mission.special_rules, ...report.mission.uncertainties, ...report.mission.sources,
      ].map(item => <p key={item}>{item}</p>)}
        <code>{report.mission.revision}</code></details>
    </>}
  </>
}

export function MissionPanel({view, roster, saved, index, save, next}: {view: View; roster: Roster; saved: Saved[];
  index: MissionIndex; save: (update: PlanUpdate) => Promise<void>; next: () => void}) {
  const [tab, setTab] = useState('Objectives')
  const [deck, setDeck] = useState('archive-2023')
  const [report, setReport] = useState<MissionView | null>(null)
  const [personal, setPersonal] = useState(view.draft.tactical_preferences)
  const [notes, setNotes] = useState(view.draft.game_notes)
  const [other, setOther] = useState('')
  const [left, setLeft] = useState(view.draft.mission)
  const [right, setRight] = useState('domination')
  const [differences, setDifferences] = useState(false)
  const [comparison, setComparison] = useState<MissionComparison | null>(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const path = '/lists/' + view.id + '/mission'
  const chooseMission = index.missions.map(item => <option key={item.id} value={item.id}>{item.name}</option>)
  async function run(operation: () => Promise<unknown>) {
    setBusy(true);setError('');setNotice('')
    try {await operation()}
    catch (failure) {setError(failure instanceof Error ? failure.message : 'Mission request failed.')}
    finally {setBusy(false)}
  }
  function update(change: PlanUpdate) {
    void run(async () => {await save(change);setNotice('List plan saved.')})
  }
  useEffect(() => {
    let active = true
    api<MissionView>(path + query({deck})).then(value => {if (active) setReport(value)})
      .catch(failure => {if (active) setError(failure.message)})
    return () => {active = false}
  }, [path, deck, view.draft.revision])
  const noteChange = (at: number, next: GameNote) => setNotes(notes.map((entry, i) => at === i ? next : entry))
  return <div className="dialog-content">
    <div className="advisor-actions">{['Objectives','Classifieds','Game plan','Notes','Compare missions'].map(title =>
      <button key={title} aria-pressed={tab === title} onClick={() => setTab(title)}>{title}</button>)}</div>
    {error && <p role="alert" className="inline-error">{error}</p>}
    {notice && <p role="status">{notice}</p>}
    <div className="advisor-controls">
      <label>Mission<select aria-label="Mission preset" value={view.draft.mission} disabled={busy}
        onChange={event => update({mission: event.target.value})}>{chooseMission}</select></label>
      <label>Game plan<select aria-label="Game-plan preset" value={view.draft.game_plan} disabled={busy}
        onChange={event => update({game_plan: event.target.value})}>
        {!index.presets.some(item => item.id === view.draft.game_plan) &&
          <option value={view.draft.game_plan}>Unavailable saved preset</option>}
        {index.presets.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
      <button onClick={next}>View mission-aware next edits</button>
    </div>
    {tab === 'Objectives' && report && <>
      {report.report.warning && index.missions.some(item => item.id === view.draft.mission) &&
        <button onClick={() => update({mission: view.draft.mission})}>Use current mission source</button>}
      <MissionSummary report={report.report} />
    </>}
    {tab === 'Classifieds' && report && <>
      <label>Classified reference<select aria-label="Classified reference" value={deck} onChange={event => setDeck(event.target.value)}>
        {index.decks.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}
      </select></label>
      <p>{report.report.covered}/{report.report.classified.length} objectives with an eligible provider · {report.report.redundant} with independent backup</p>
      <p>{words(report.report.deck.status)} · {report.report.deck.source}</p>
      {report.report.classified.map(item => <CoverageDetail key={item.objective.id} value={item} />)}
    </>}
    {tab === 'Game plan' && <>
      <PreferencesEditor value={personal} update={setPersonal} index={index} roster={roster} />
      <details><summary>Effective inherited preferences</summary><pre className="planning-json">{JSON.stringify(report?.preferences || {}, null, 2)}</pre></details>
      <button disabled={busy} onClick={() => update({preferences: personal})}>Save list priorities</button>
    </>}
    {tab === 'Notes' && <>
      {notes.map((note, i) => <section className="candidate planning-fields" key={i}>
        <label>Section<select value={note.section} onChange={event => noteChange(i, {...note, section: event.target.value})}>
          {noteSections.map(section => <option key={section}>{section}</option>)}</select></label>
        <label>Note<textarea value={note.text} onChange={event => noteChange(i, {...note, text: event.target.value})} /></label>
        <label>Refer to a trooper<select value="" onChange={event => {
          if (event.target.value && !note.trooper_ids.includes(event.target.value)) noteChange(i, {
            ...note, trooper_ids: [...note.trooper_ids, event.target.value],
          })
        }}><option value="">Choose a purchased trooper</option>{view.draft.troopers.map(t =>
          <option key={t.id} value={t.id}>{roster.profiles[t.profile_id]?.name} · Group {t.group}</option>)}</select></label>
        <label>Refer to a block<select value="" onChange={event => {
          if (event.target.value && !note.block_ids.includes(event.target.value)) noteChange(i, {
            ...note, block_ids: [...note.block_ids, event.target.value],
          })
        }}><option value="">Choose a block</option>{view.overview.blocks.map(b =>
          <option key={b.id} value={b.id}>{b.name}</option>)}</select></label>
        {[...note.trooper_ids, ...note.block_ids].map(id => {
          const trooper = view.draft.troopers.find(t => t.id === id)
          const block = view.overview.blocks.find(b => b.id === id)
          return <button key={id} type="button" onClick={() => noteChange(i, {...note,
            trooper_ids: note.trooper_ids.filter(token => token !== id), block_ids: note.block_ids.filter(token => token !== id)})}>
            {trooper ? roster.profiles[trooper.profile_id]?.name : block?.name || `Stale reference ${id}`} ×</button>
        })}
        <button onClick={() => setNotes(notes.filter((_, at) => at !== i))}>Remove note</button>
      </section>)}
      <div className="advisor-actions">
        <button onClick={() => setNotes([...notes, {section: 'General', text: '', trooper_ids: [], block_ids: []}])}>Add note</button>
        <button disabled={busy} onClick={() => update({notes})}>Save game-plan notes</button>
      </div>
    </>}
    {tab === 'Compare missions' && <>
      <div className="advisor-controls">
        <label>Comparison army<select aria-label="Mission comparison army" value={other} onChange={event => setOther(event.target.value)}>
          <option value="">Same army</option>{saved.filter(item => item.id !== view.id && item.snapshot_revision === view.draft.snapshot_revision)
            .map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
        <label>Left mission<select aria-label="Left mission" value={left} onChange={event => setLeft(event.target.value)}>{chooseMission}</select></label>
        <label>Right mission<select aria-label="Right mission" value={right} onChange={event => setRight(event.target.value)}>{chooseMission}</select></label>
        <label className="check"><input type="checkbox" checked={differences} onChange={event => setDifferences(event.target.checked)} />
          Show only changed army metrics</label>
        <button disabled={busy} onClick={() => void run(async () => setComparison(await api<MissionComparison>(path + '/compare', 'POST',
          {other_id: other || undefined, left_mission: left, right_mission: right, differences})))}>Evaluate comparison</button>
      </div>
      {comparison && <>
        <div className="planning-comparison" aria-label="Mission comparison">
          {([['Current army', comparison.left, comparison.left_collection], ['Comparison army', comparison.right, comparison.right_collection]] as const)
            .map(([label, item, physical]) => <section key={label} aria-label={label}>
              <MissionSummary report={item} /><p>Classifieds · {item.covered} covered · {item.redundant} independent backup</p>
              <p>Collection · {physical.required - physical.missing}/{physical.required} bodies represented</p>
            </section>)}
        </div>
        <details><summary>Compare Orders, command, capacities and resilience</summary>
          <div className="advisor-table"><table><tbody>{comparison.rows.map(row => <tr key={row.label}>
            <th scope="row">{row.label}</th><td>{row.left}</td><td>{row.right}</td></tr>)}</tbody></table></div>
        </details>
      </>}
    </>}
  </div>
}
