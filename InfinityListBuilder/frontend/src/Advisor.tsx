import {useEffect, useState} from 'react'
import {api, query} from './api'
import type {AdvisorOption, Assessment, CapabilityChange, CompareRow, Impact, Resource, Roster, Saved, StressReport, View} from './api'
import {categories, exactProfile, signed, words} from './display'
import {CollectionStatus} from './Collection'

const tabs = ['Assessment', 'Next edits', 'Fireteam comparison', 'Resilience', 'Compare lists'] as const
type Tab = typeof tabs[number]

function SummaryList({items}: {items: string[]}) {
  return <ul>{items.map((item, index) => <li key={index}>{item}</li>)}</ul>
}

function breakdown(values: Record<string, number>, delta = false) {
  return Object.entries(values).filter(([, value]) => value).map(([label, value]) =>
    `${words(label)} ${delta ? signed(value) : value}`).join(' · ') || '—'
}

function resources(value: Resource) {
  return `${value.points} pts · ${value.swc} SWC${Number(value.swc_bonus) ? ` · +${value.swc_bonus} SWC allowance` : ''} · ${value.slots} slots`
}

function Changes({changes}: {changes: CapabilityChange[]}) {
  return changes.length ? <ul>{changes.map(change => <li key={change.id}><strong>{change.label}</strong> · {words(change.kind)}
    {' · '}{change.before_providers.length} → {change.after_providers.length} providers
    {' · '}{change.before_usable} → {change.after_usable} usable
    {' · '}{change.before_domains} → {change.after_domains} independent domains
    {!!(change.before_groups.length || change.after_groups.length) && <>{' · '}Groups {change.before_groups.join(', ') || '—'} → {change.after_groups.join(', ') || '—'}</>}
    {change.access_moves.map(([id, from, to]) => <p key={id}>{id} · Group {from} → {to}</p>)}
    {!!change.dependencies.length && <p>{change.dependencies.join(' · ')}</p>}
  </li>)}</ul> : <p className="muted">No tracked capability changes.</p>
}

export function FitDetails({fit}: {fit: Impact}) {
  return <details className="advisor-fit"><summary>Contextual fit {signed(fit.score)} · Explain ranking</summary>
    {fit.base_score !== null && <p>Base {signed(fit.base_score)} · Mission {signed(fit.mission_score)} · Personal {signed(fit.personal_score)}</p>}
    <p>{resources(fit.before)} → {resources(fit.after)}</p>
    {fit.factors.length ? <ul>{fit.factors.map((factor, index) => <li key={index}>{signed(factor.points)} · {factor.reason}</li>)}</ul>
      : <p className="muted">No weighted changes.</p>}
    <details><summary>Marginal capability changes</summary><Changes changes={fit.capabilities} /></details>
    {!!fit.rule_effects.length && <details><summary>Changes to tactical advice</summary><SummaryList items={fit.rule_effects} /></details>}
    {!!fit.weaknesses.length && <details><summary>Remaining weaknesses</summary><SummaryList items={fit.weaknesses} /></details>}
  </details>
}

function OrderDetails({value, resolve}: {value: Assessment; resolve: (id: string) => string}) {
  return <div className="advisor-groups">{value.groups.map(group => <section key={group.id}>
    <strong>Group {group.id} · {group.flexible_regular} flexible Regular · {group.irregular} Irregular</strong>
    {group.restricted.filter(order => order.kind !== 'irregular').map((order, index) =>
      <p key={index}>{order.quantity} {words(order.kind)} · {resolve(order.provider)}{order.condition && ' · ' + order.condition}
        {!!order.recipients.length && ` · Eligible: ${order.recipients.map(resolve).join(', ')}`}</p>)}
  </section>)}</div>
}

function AssessmentDetails({value, view, resolve, preference, scenario = false}: {value: Assessment; view: View; resolve: (id: string) => string
  preference?: (id: string, kind: 'omit' | 'protect') => void; scenario?: boolean}) {
  const dimensions = [...new Set(value.coverage.map(item => item.dimension))]
  return <>
    <p>{value.specialists.length} unique Specialists · {value.scoring_routes.length} usable independent scoring routes · {value.attack_routes.length} usable independent attack routes</p>
    <OrderDetails value={value} resolve={resolve} />
    <details open><summary>Dependencies and single points of failure</summary>
      {value.critical.length ? <SummaryList items={value.critical} /> : <p>No single points of failure among the tracked critical roles.</p>}
      {value.synergies.map(item => <p key={item.id}><strong>{item.label}</strong> · {words(item.availability)} · {item.providers.map(resolve).join(', ')} · {item.source}</p>)}
    </details>
    {!!Object.keys(value.findings).length && <details open><summary>Command and Order findings</summary>
      {Object.entries(value.findings).map(([key, items]) => <section key={key}><h3>{key}</h3><SummaryList items={items} /></section>)}
    </details>}
    {dimensions.map(dimension => <details key={dimension}><summary>{dimension} coverage</summary>
      {value.coverage.filter(item => item.dimension === dimension).map(item => <details className="advisor-coverage" key={item.id}>
        <summary>{item.label} · {words(item.status)} · {item.usable}/{item.providers.length} usable · {item.independent_domains.length} independent domains</summary>
        {item.providers.map((provider, index) => <div className="advisor-provider" key={index}>
          <strong>{provider.name} · Group {provider.group} · {words(provider.availability)}</strong>
          <p>{provider.subtype} · {provider.profile_id} · {provider.team_id ? `Shares Fireteam ${provider.team_id}` : 'Independent domain'}</p>
          {[provider.condition, provider.activation, ...provider.deployment,
            ...provider.restricted_orders.map(words), ...provider.support_ids.map(id => 'Support: ' + resolve(id))]
            .filter(Boolean).map((line, i) => <p key={i}>{line}</p>)}
          <small>{words(provider.confidence)} · {provider.source.path}</small>
        </div>)}
        {preference && <div className="advisor-actions">
          <button aria-pressed={view.draft.intentional_omissions.includes(item.id)} onClick={() => preference(item.id, 'omit')}>
            {view.draft.intentional_omissions.includes(item.id) ? 'Clear deliberate omission' : 'Mark deliberately omitted'}</button>
          <button aria-pressed={view.draft.protected_capabilities.includes(item.id)} onClick={() => preference(item.id, 'protect')}>
            {view.draft.protected_capabilities.includes(item.id) ? 'Clear protection' : 'Protect capability'}</button>
        </div>}
      </details>)}
    </details>)}
    <details><summary>Specialist types</summary>{Object.entries(value.specialist_types).map(([type, ids]) =>
      <p key={type}>{type} · {ids.map(resolve).join(', ')}</p>)}</details>
    <details><summary>{scenario ? 'Concentration' : 'Concentration and assumptions'}</summary>
      {value.concentration.map(item => <p key={item.domain}>Group {item.group} · {item.domain} · {item.available_points}/{item.points} pts available · {item.roles.map(words).join(', ')}</p>)}
      {!scenario && <SummaryList items={value.assumptions} />}
    </details>
  </>
}

function FormationComparison({options, review}: {options: AdvisorOption[]; review: (items: AdvisorOption[], title: string) => void}) {
  const solos = options.filter(item => item.formations[0] === 'Independent' && item.standalone)
  const solo = solos.sort((a, b) => a.standalone!.points - b.standalone!.points)[0]?.standalone
  return <div className="advisor-table"><table><caption>Exact catalog configurations against the same saved army</caption>
    <thead><tr><th scope="col">Configuration</th>{options.map((item, index) => <th scope="col" key={index}>
      {item.title}<small>{item.formations.join(' · ')}</small></th>)}</tr></thead>
    <tbody>
      {[
        ['Evidence and grade', (item: AdvisorOption) => `${words(item.status || '')} · ${item.grade ?? 'Unrated'}${item.evidence ? ' · ' + item.evidence : ''}`],
        ['Purchases', (item: AdvisorOption) => item.members.join(' · ')],
        ['Package cost', (item: AdvisorOption) => item.standalone && resources(item.standalone)],
        ['Relative to cheapest audited independent package', (item: AdvisorOption) => solo && item.standalone &&
          `${signed(item.standalone.points - solo.points)} pts · ${signed(Number(item.standalone.swc) - Number(item.standalone.swc_bonus) - Number(solo.swc) + Number(solo.swc_bonus))} net SWC · ${signed(item.standalone.slots - solo.slots)} slots`],
        ['Army budget and Orders', (item: AdvisorOption) => item.preview && <>
          <p>{signed(item.preview.delta.points)} pts · {signed(item.preview.delta.swc_spent)} SWC spent · {signed(item.preview.delta.swc_bonus)} SWC allowance · {signed(item.preview.delta.slots)} slots</p>
          <p>Package Orders · {breakdown(item.standalone?.orders || {})}</p><p>Army Order changes · {breakdown(item.preview.delta.orders, true)}</p></>],
        ['Fireteam allowances and bonuses', (item: AdvisorOption) => <><p>Package · {breakdown(item.standalone?.allowances || {})}</p>
          <p>Army change · {breakdown(item.preview?.delta.allowances || {}, true)}</p><p>{item.team_bonuses.join(' · ')}</p></>],
        ['Escort contribution', (item: AdvisorOption) => item.escort_value.join(' · ')],
        ['Competition and validation', (item: AdvisorOption) => <>{words(item.preview?.analysis.status || 'unavailable')}
          {item.competing_teams.length ? <p>Competing teams · {item.competing_teams.join(' · ')}</p> : null}<p>{item.limitation}</p></>],
        ['Contextual fit', (item: AdvisorOption) => item.fit && <FitDetails fit={item.fit} />],
        ['Physical collection', (item: AdvisorOption) => item.preview?.collection &&
          <CollectionStatus value={item.preview.collection.summary} />],
        ['Change', (item: AdvisorOption) => item.edit ? <button onClick={() => review([item], 'Review Fireteam configuration')}>Review change</button>
          : item.kind === 'current' ? 'Current configuration' : 'Unavailable'],
      ].map(([label, render]) => <tr key={String(label)}><th scope="row">{String(label)}</th>{options.map((item, index) =>
        <td key={index}>{(render as (item: AdvisorOption) => React.ReactNode)(item) || '—'}</td>)}</tr>)}
    </tbody>
  </table></div>
}

export function AdvisorPanel({view, roster, saved, review, savePreferences, nextFirst = false}: {view: View; roster: Roster; saved: Saved[]
  nextFirst?: boolean
  review: (items: AdvisorOption[], title: string) => void; savePreferences: (omissions: string[], protectedIds: string[]) => Promise<void>}) {
  const [tab, setTab] = useState<Tab>(nextFirst ? 'Next edits' : 'Assessment')
  const [assessment, setAssessment] = useState<Assessment | null>(null)
  const [next, setNext] = useState<AdvisorOption[]>([])
  const [formations, setFormations] = useState<AdvisorOption[]>([])
  const [shown, setShown] = useState(4)
  const [scenario, setScenario] = useState<StressReport | null>(null)
  const [mode, setMode] = useState('member')
  const [target, setTarget] = useState('')
  const [network, setNetwork] = useState('')
  const [strategos, setStrategos] = useState(true)
  const [profile, setProfile] = useState('')
  const [group, setGroup] = useState(1)
  const [replace, setReplace] = useState('')
  const [role, setRole] = useState('')
  const [optIn, setOptIn] = useState(false)
  const [other, setOther] = useState('')
  const [differences, setDifferences] = useState(false)
  const [rows, setRows] = useState<CompareRow[] | null>(null)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [result, setResult] = useState('')
  const path = `/lists/${view.id}/advisor`
  const resolve = (id: string) => {
    const member = view.draft.troopers.find(trooper => trooper.id === id)
    return member ? `${roster.profiles[member.profile_id]?.name || member.profile_id} (G${member.group})` : id
  }
  const selectedBlock = view.draft.blocks.find(item => item.id === replace)
  const exactOptions = Object.values(roster.profiles).filter(item => item.slots && (!selectedBlock ||
    view.draft.troopers.some(trooper => trooper.profile_id === item.id && selectedBlock.member_ids.includes(trooper.id))))

  async function load(action: () => Promise<void>) {
    setMessage(''); setBusy(true)
    try { await action() }
    catch (error) { setMessage(error instanceof Error ? error.message : 'The advisor request failed.') }
    finally { setBusy(false) }
  }

  useEffect(() => {
    let active = true
    setAssessment(null); setNext([]); setFormations([]); setScenario(null); setRows(null); setResult(''); setMessage('')
    api<Assessment>(path).then(value => { if (active) setAssessment(value) })
      .catch(error => { if (active) setMessage(error.message) })
    if (nextFirst) {
      setBusy(true)
      api<AdvisorOption[]>(path + '/next').then(value => {if (active) {setNext(value);setResult('next')}})
        .catch(error => {if (active) setMessage(error.message)})
        .finally(() => {if (active) setBusy(false)})
    }
    return () => { active = false }
  }, [path, view.draft.revision, nextFirst])

  function preference(id: string, kind: 'omit' | 'protect') {
    const omit = view.draft.intentional_omissions
    const protect = view.draft.protected_capabilities
    const toggle = (values: string[]) => values.includes(id) ? values.filter(item => item !== id) : [...values, id]
    void load(() => savePreferences(kind === 'omit' ? toggle(omit) : omit.filter(item => item !== id),
      kind === 'protect' ? toggle(protect) : protect.filter(item => item !== id)))
  }

  return <div className="dialog-content advisor">
    <div className="advisor-actions" aria-label="Advisor views">{tabs.map(item => <button key={item}
      aria-pressed={tab === item} disabled={busy} onClick={() => {
        setTab(item); setMessage(''); setResult('')
        if (item === 'Next edits') void load(async () => { setNext(await api<AdvisorOption[]>(path + '/next')); setResult('next') })
      }}>{item}</button>)}</div>
    {busy && <p role="status">Evaluating…</p>}
    {message && <p role="alert" className="inline-error">{message}</p>}
    {tab === 'Assessment' && (assessment ? <AssessmentDetails value={assessment} view={view} resolve={resolve} preference={preference} />
      : !message && <p role="status">Loading capability assessment…</p>)}
    {tab === 'Next edits' && <>
      {!busy && result === 'next' && !next.length && <p className="empty">No eligible single edit in the audited search improves the current contextual score.</p>}
      {next.map((item, index) => <article className="candidate" key={index}>
        <h3>{item.title}{item.group && ` · Group ${item.group}`}</h3>
        <p>{[item.grade, item.status && words(item.status), item.preview && words(item.preview.analysis.status)].filter(Boolean).join(' · ')}</p>
        {!!item.members.length && <p>{item.members.join(' · ')}</p>}
        {!!item.affected_troopers.length && <p>Affected purchases · {item.affected_troopers.map(id => {
          const added = item.preview?.proposed.troopers.find(trooper => trooper.id === id)
          return added ? `${roster.profiles[added.profile_id]?.name || added.profile_id} (G${added.group})` : resolve(id)
        }).join(', ')}</p>}
        {!!item.affected_blocks.length && <p>Affected blocks · {item.affected_blocks.map(id =>
          view.overview.blocks.find(block => block.id === id)?.name || item.title).join(', ')}</p>}
        {item.fit && <FitDetails fit={item.fit} />}
        {item.preview?.collection && <CollectionStatus value={item.preview.collection.summary} />}
        <button onClick={() => review([item], 'Review next edit')}>Review change</button>
      </article>)}
    </>}
    {tab === 'Fireteam comparison' && <>
      <form className="advisor-controls" onSubmit={event => {
        event.preventDefault(); setShown(4); setFormations([])
        void load(async () => { setFormations(await api<AdvisorOption[]>(path + '/formations' + query({
          profile_id: profile, group, role, replace_block: replace, opt_in: optIn,
        }))); setResult('formations') })
      }}>
        <label>Baseline purchase<select aria-label="Baseline purchase" value={replace} onChange={event => {setReplace(event.target.value);setProfile('')}}>
          <option value="">Add to current army</option>{view.draft.blocks.filter(item =>
            view.draft.troopers.some(trooper => trooper.owner_block_id === item.id)).map(item =>
            <option key={item.id} value={item.id}>{view.overview.blocks.find(block => block.id === item.id)?.name || item.id}</option>)}
        </select></label>
        <label>Exact key profile<select aria-label="Exact key profile" required value={profile} onChange={event => setProfile(event.target.value)}>
          <option value="">Choose loadout</option>{exactOptions.map(item => <option key={item.id} value={item.id}>{exactProfile(item)}</option>)}
        </select></label>
        <label>Combat Group<select aria-label="Comparison Combat Group" disabled={!!replace} value={selectedBlock?.group ?? group} onChange={event => setGroup(Number(event.target.value))}>
          <option value={1}>Group 1</option><option value={2}>Group 2</option></select></label>
        <label>Role filter<select aria-label="Comparison role" value={role} onChange={event => setRole(event.target.value)}>
          <option value="">Use exact key profile</option>{categories.map(item => <option key={item} value={item}>{words(item)}</option>)}</select></label>
        <label className="check"><input type="checkbox" checked={optIn} onChange={event => setOptIn(event.target.checked)} /> Conditional and tentative evidence</label>
        <button className="primary" disabled={busy}>Compare configurations</button>
      </form>
      {formations.length ? <><FormationComparison options={formations.slice(0, shown)} review={review} />
        {shown < formations.length && <button onClick={() => setShown(shown + 4)}>Show more configurations</button>}</>
        : result === 'formations' && <p>No audited configurations match the selected exact loadout and role.</p>}
    </>}
    {tab === 'Resilience' && <>
      <form className="advisor-controls" onSubmit={event => {
        event.preventDefault()
        void load(async () => setScenario(await api<StressReport>(path + '/stress', 'POST', {
          unavailable: mode === 'member' && target ? [target] : [], disrupted_teams: mode === 'disrupted' && target ? [target] : [],
          unavailable_teams: mode === 'team' && target ? [target] : [], placed_network: network ? [network] : [], strategos,
        })))
      }}>
        <label>Scenario<select aria-label="Scenario" value={mode} onChange={event => {setMode(event.target.value);setTarget('')}}>
          <option value="member">Trooper unavailable</option><option value="disrupted">Fireteam disrupted</option>
          <option value="team">Entire Fireteam unavailable</option><option value="assumptions">Change activation assumptions only</option>
        </select></label>
        {mode !== 'assumptions' && <label>Target<select aria-label="Scenario target" required value={target} onChange={event => setTarget(event.target.value)}>
          <option value="">Choose target</option>{mode === 'member' ? view.draft.troopers.map(item =>
            <option key={item.id} value={item.id}>{resolve(item.id)} · {item.profile_id}</option>) : view.draft.teams.map(item =>
              <option key={item.id} value={item.id}>{roster.teams[item.family_id]?.name} · {words(item.formation)}</option>)}
        </select></label>}
        <label>Assume network device placed<select aria-label="Placed network device" value={network} onChange={event => setNetwork(event.target.value)}>
          <option value="">No placement assumed</option>{assessment?.coverage.find(item => item.id === 'projection')?.providers
            .filter(item => item.availability === 'conditional').map(item => <option key={item.trooper_id} value={item.trooper_id}>
              {resolve(item.trooper_id)} · {item.subtype}</option>)}
        </select></label>
        <label className="check"><input type="checkbox" checked={strategos} onChange={event => setStrategos(event.target.checked)} /> Use Strategos when available</label>
        <button className="primary" disabled={busy}>Run scenario</button>
      </form>
      {scenario && <section className="scenario-result" aria-label="Scenario result">
        <h3>Hypothetical availability</h3>
        <p>{scenario.baseline.attack_routes.length} → {scenario.scenario.attack_routes.length} independent attack routes · {scenario.baseline.scoring_routes.length} → {scenario.scenario.scoring_routes.length} independent scoring routes</p>
        <p>Order changes · {breakdown(scenario.orders, true)}</p>
        <p>Available command · {scenario.scenario.command.map(resolve).join(', ') || 'None'}</p>
        {!!scenario.lost_synergies.length && <p>Lost or changed synergies · {scenario.lost_synergies.join(' · ')}</p>}
        {scenario.scenario.teams.map(item => <p key={item.id}>{item.name} · FT{item.level} · {item.available_points}/{item.points} pts available
          {item.disruption && ' · ' + item.disruption} {item.bonuses.join(' · ')}</p>)}
        <details open><summary>Scenario assumptions</summary><SummaryList items={scenario.scenario.assumptions} /></details>
        <details open><summary>Capability changes</summary><Changes changes={scenario.changes} /></details>
        <details><summary>Surviving providers and Orders</summary><AssessmentDetails value={scenario.scenario} view={view} resolve={resolve} scenario /></details>
      </section>}
    </>}
    {tab === 'Compare lists' && <>
      <form className="advisor-controls" onSubmit={event => {
        event.preventDefault()
        void load(async () => setRows(await api<CompareRow[]>(path + '/compare/' + encodeURIComponent(other))))
      }}>
        <label>Saved comparison list<select aria-label="Saved comparison list" required value={other} onChange={event => {setOther(event.target.value);setRows(null)}}>
          <option value="">Choose a saved list</option>{saved.filter(item => item.id !== view.id && item.snapshot_revision === view.draft.snapshot_revision)
            .map(item => <option key={item.id} value={item.id}>{item.name || 'Untitled list'}</option>)}
        </select></label>
        <label className="check"><input type="checkbox" checked={differences} onChange={event => setDifferences(event.target.checked)} /> Show differences only</label>
        <button className="primary" disabled={busy}>Compare saved lists</button>
      </form>
      {rows && (differences && !rows.some(row => row.different) ? <p>No differences in the tracked measures.</p> :
        <div className="advisor-table"><table><caption>Saved list comparison</caption>
          <thead><tr><th scope="col">Measure</th><th scope="col">{view.draft.name || 'Current list'}</th>
            <th scope="col">{saved.find(item => item.id === other)?.name || 'Comparison list'}</th></tr></thead>
          <tbody>{rows.filter(row => !differences || row.different).map(row => <tr key={row.label} className={row.different ? 'different' : ''}>
            <th scope="row">{row.label}</th><td>{row.left}</td><td>{row.right}</td></tr>)}</tbody>
        </table></div>)}
    </>}
  </div>
}
