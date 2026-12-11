import {useEffect, useMemo, useState} from 'react'
import {api, query} from './api'
import type {Action, Candidate, ConfigSelection, Roster, View} from './api'
import {categories, exactProfile, formationLabel, searchText, words} from './display'
import {FitDetails} from './Advisor'
import {CollectionStatus, collectionModes} from './Collection'

export type CatalogPosition = {category: string; group: number; block?: string}

export function Catalog({view, roster, position, setPosition, choose, edit}: {
  view: View; roster: Roster; position: CatalogPosition; setPosition: (position: CatalogPosition) => void
  choose: (request: ConfigSelection, title: string) => void; edit: (action: Action, title: string) => void
}) {
  const [manual, setManual] = useState(false)
  const [search, setSearch] = useState('')
  const [unit, setUnit] = useState('')
  const [profile, setProfile] = useState('')
  const [formation, setFormation] = useState('')
  const [rating, setRating] = useState('')
  const [sort, setSort] = useState('grade')
  const [ownership, setOwnership] = useState('')
  const [maxMissing, setMaxMissing] = useState('')
  const [remaining, setRemaining] = useState('')
  const [proxyTier, setProxyTier] = useState('')
  const [optIn, setOptIn] = useState(false)
  const [showUnavailable, setShowUnavailable] = useState(false)
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [page, setPage] = useState(12)
  const {category, group} = position
  useEffect(() => {
    if (manual) return
    let active = true
    setBusy(true)
    setError('')
    setPage(12)
    api<Candidate[]>('/lists/' + view.id + '/candidates' + query({
      category, group, unit_id: unit, profile_id: profile, formation, rating, sort,
      exact_owned: ownership === 'exact', approved_available: ownership === 'approved',
      max_missing: maxMissing, min_remaining: remaining, proxy_tier: proxyTier,
      status: optIn ? 'approved,conditional,tentative' : 'approved', include_unavailable: showUnavailable,
    })).then(result => { if (active) setCandidates(result) })
      .catch(failure => { if (active) { setError(failure.message); setCandidates([]) } })
      .finally(() => { if (active) setBusy(false) })
    return () => { active = false }
  }, [view.id, view.draft.revision, view.collection.inventory_revision, category, group, unit, profile, formation,
    rating, sort, ownership, maxMissing, remaining, proxyTier, optIn, manual, showUnavailable])
  const selectable = useMemo(() => Object.values(roster.profiles).filter(item => item.slots || item.servant), [roster])
  const profiles = selectable.filter(item => (!unit || item.unit_id === Number(unit)))
  const match = search.trim().toLowerCase()
  const matching = candidates.filter(candidate => !match || [
    candidate.title, candidate.configuration.label, candidate.configuration.id, candidate.rating,
    ...candidate.configuration.tactical_tags,
    ...candidate.configuration.members.flatMap(member => [member.label, ...member.tactical_tags,
      roster.profiles[member.profile_id] ? searchText(roster.profiles[member.profile_id], roster) : member.profile_id]),
  ].join(' ').toLowerCase().includes(match))
  const listing = profiles.filter(item => (!profile || profile === item.id) && (!match || searchText(item, roster).includes(match)))
  const [controller, setController] = useState('')
  return <aside className="panel catalog" aria-label="Candidate selection">
    <div className="panel-header"><div><div className="eyebrow">Recruitment</div><h2>Find a block</h2></div>
      <span className="panel-mark" aria-hidden="true">⌕</span></div>
    <div className="catalog-filters">
      <div className="switch" aria-label="Recruitment mode">
        <button aria-pressed={!manual} onClick={() => setManual(false)}>Catalog</button>
        <button aria-pressed={manual} onClick={() => setManual(true)}>Manual</button>
      </div>
      <label>Search<input placeholder="Unit, weapon, capability…" value={search} onChange={event => {
        setSearch(event.target.value); setPage(12)
      }} /></label>
      <div className="filter-pair">
        <label>Category<select aria-label="Category" value={category} onChange={event => setPosition({category: event.target.value, group})}>
          <option value="">All categories</option>{categories.map(value => <option key={value} value={value}>{words(value)}</option>)}
        </select></label>
        <label>Group<select aria-label="Group" value={group} onChange={event => setPosition({category, group: Number(event.target.value)})}>
          <option value={1}>Group 1</option><option value={2}>Group 2</option>
        </select></label>
      </div>
      <label>Key unit<select aria-label="Key unit" value={unit} onChange={event => { setUnit(event.target.value); setProfile('') }}>
        <option value="">All units</option>
        {Object.values(roster.units).sort((a, b) => a.name.localeCompare(b.name)).map(value =>
          <option key={value.id} value={value.id}>{value.name}</option>)}
      </select></label>
      <label>Profile<select aria-label="Profile" value={profile} onChange={event => setProfile(event.target.value)}>
        <option value="">All loadouts</option>{profiles.map(item => <option value={item.id} key={item.id}>{exactProfile(item)}</option>)}
      </select></label>
      {manual ? <label>Servant controller<select value={controller} onChange={event => setController(event.target.value)}>
        <option value="">Choose a controller when adding a Servant</option>
        {view.draft.troopers.map(t => <option key={t.id} value={t.id}>{roster.profiles[t.profile_id]?.name} · Group {t.group}</option>)}
      </select></label> : <>
        <label>Sort candidates<select aria-label="Candidate sort" value={sort} onChange={event => setSort(event.target.value)}>
          <option value="grade">Catalog grade</option><option value="contextual">Contextual fit</option>
          <option value="collection">Physical collection</option>
        </select></label>
        <details><summary>Collection filters · {collectionModes[view.draft.collection.mode]}</summary>
          <label>Representability<select aria-label="Representability" value={ownership} onChange={event => setOwnership(event.target.value)}>
            <option value="">Any result</option><option value="exact">Exact owned only</option>
            <option value="approved">Available with approved proxies</option>
          </select></label>
          <label>Maximum unresolved bodies<input type="number" min="0" value={maxMissing} onChange={event => setMaxMissing(event.target.value)} /></label>
          <label>Minimum unused compatible bodies<input type="number" min="0" value={remaining} onChange={event => setRemaining(event.target.value)} /></label>
          <label>Assigned proxy tier<select value={proxyTier} onChange={event => setProxyTier(event.target.value)}>
            <option value="">Any</option>{['A', 'B', 'C'].map(item => <option key={item}>{item}</option>)}</select></label>
        </details>
        <div className="formation-tabs" aria-label="Formation filters">
          {['', 'solo', 'duo', 'haris', 'core'].map(value => <button key={value} aria-pressed={formation === value}
            onClick={() => setFormation(value)}>{value ? words(value) : 'All'}</button>)}
        </div>
        <label className="check"><input type="checkbox" checked={showUnavailable}
          onChange={event => setShowUnavailable(event.target.checked)} /> Show unavailable choices</label>
        <div className="filter-pair options">
          <label className="check"><input type="checkbox" checked={optIn} onChange={event => setOptIn(event.target.checked)} /> Conditional &amp; tentative</label>
          <label className="rating">Grade<select aria-label="Grade" value={rating} onChange={event => setRating(event.target.value)}>
            <option value="">Any</option>{['A+', 'A', 'A−', 'B+', 'B', 'B−', 'C'].map(value => <option key={value}>{value}</option>)}
          </select></label>
        </div>
      </>}
    </div>
    <div className="results-header">{manual ? listing.length + ' roster profiles' : busy ? 'Checking availability…'
      : matching.length + (showUnavailable ? ' configurations' : ' available configurations')}</div>
    <div className="catalog-results">
      {error && <p role="alert" className="inline-error">{error}</p>}
      {manual ? listing.slice(0, page).map(item => <article className="candidate" key={item.id}>
        <h3>{item.name}</h3><p>{exactProfile(item).split(' · ').slice(1).join(' · ')}</p>
        <button disabled={item.servant && !controller} onClick={() => edit({
          kind: 'add', id: crypto.randomUUID(), profile_id: item.id, group, destination: position.block,
          parent_id: item.servant ? controller : undefined, role: category || undefined,
        }, item.name)}>Preview · {item.points} pts / {item.swc} SWC</button>
      </article>) : !busy && matching.slice(0, page).map(candidate => <article className="candidate" key={candidate.configuration.id}>
        <div className="candidate-heading"><h3>{candidate.title}</h3>{candidate.rating && <span className="badge">{candidate.rating}</span>}</div>
        <div className="candidate-id">{candidate.configuration.id}
          {candidate.status !== 'approved' && <span className="status-label"> · {words(candidate.status)}</span>}
        </div>
        <p>{candidate.configuration.members.map(member => (member.quantity > 1 ? member.quantity + '× ' : '') + member.label).join(' · ')}</p>
        <div className="choice-list">{candidate.formations.map((form, index) => {
          const available = candidate.availability[index]
          return <div key={index} className="choice"><button disabled={available?.accepted === false} onClick={() => choose({
            expected_revision: view.draft.revision, block_id: candidate.block_id,
            configuration_id: candidate.configuration.id, instance_id: crypto.randomUUID(), group,
            role: category || undefined, formations: form.choices, families: form.families, opt_in: optIn,
          }, candidate.title + ' / ' + formationLabel(candidate, form, roster))}>
            <span>{formationLabel(candidate, form, roster)}</span><strong>{form.points} / {form.swc_spent}</strong>
          </button>{available?.reason && <small>{available.reason}</small>}
          {available?.accepted && available.points !== form.points &&
            <small>{available.points} pts incremental · existing support reused</small>}
          {available?.collection && <CollectionStatus value={available.collection} />}
          {available?.tactical && <FitDetails fit={available.tactical} />}</div>
        })}</div>
        <details className="rationale"><summary>Capabilities &amp; rationale</summary>
          <p>{candidate.configuration.tactical_tags.join(' · ')}</p><p>{candidate.configuration.rationale}</p>
          {candidate.advice.map(item => <p key={item.rule_id}>{item.explanation}</p>)}
        </details>
      </article>)}
      {!busy && !(manual ? listing.length : matching.length) && !error && <p className="empty">No results for these filters. Try another group, formation, or profile.</p>}
      {(manual ? listing.length : matching.length) > page && <button className="wide" onClick={() => setPage(page + 12)}>Show more</button>}
    </div>
  </aside>
}
