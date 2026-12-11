import {useState} from 'react'
import {api, query} from './api'
import type {Block, Candidate, LibraryState, LibraryView, MissionIndex, PersonalTemplate, Preferences, Roster, UserMark, View} from './api'
import {PreferencesEditor, Weights} from './Mission'
import {formationLabel, words} from './display'

export function CandidateMark({candidate, roster, library, save}: {candidate: Candidate; roster: Roster;
  library: LibraryState; save: (item: UserMark) => Promise<void>}) {
  const config = candidate.configuration
  const options = [
    {kind: 'configuration', key: config.id, name: 'Exact configuration'}, {kind: 'block', key: candidate.block_id, name: 'Block'},
    ...candidate.formations.map(form => ({kind: 'formation', key: config.id + '@' + Object.entries(form.choices)
      .sort(([a], [b]) => a.localeCompare(b)).map(([id, value]) => `${id}=${value}/${form.families[id] || ''}`).join(','),
      name: formationLabel(candidate, form, roster)})),
    ...[...new Set(config.members.map(item => item.profile_id))].flatMap(key => {
      const profile = roster.profiles[key]
      return profile ? [{kind: 'profile', key, name: profile.name + ' · ' + key}] : []
    }),
    ...[...new Set(config.members.map(item => roster.profiles[item.profile_id]?.unit_id))].flatMap(key =>
      key != null ? [{kind: 'unit', key: String(key), name: 'Unit · ' + roster.units[key]?.name}] : []),
  ]
  return <PersonalMark army={roster.id} options={options} library={library} save={save} />
}

export function PersonalMark({army, options, library, save}: {army: number;
  options: {kind: string; key: string; name: string}[]; library: LibraryState; save: (item: UserMark) => Promise<void>}) {
  const [target, setTarget] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const selected = options.find(entry => entry.kind + ':' + entry.key === target) || options[0]
  const id = army + ':' + selected.kind + ':' + selected.key
  const existing = library.marks[id]
  const blank: UserMark = {army, kind: selected.kind as UserMark['kind'], key: selected.key,
    favorite: false, hidden: false, rating: null, note: ''}
  return <details className="planning-fields">
    <summary>Personal mark</summary>
    <label>Mark target<select aria-label="Mark target" value={selected.kind + ':' + selected.key} onChange={event => setTarget(event.target.value)}>
      {options.map((entry, i) => <option key={i} value={entry.kind + ':' + entry.key}>{entry.name}</option>)}</select></label>
    <form key={id + ':' + library.revision} className="planning-fields" onSubmit={event => {
      event.preventDefault(); setError(''); setBusy(true)
      const fields = new FormData(event.currentTarget)
      void save({...blank, favorite: fields.has('favorite'), hidden: fields.has('hidden'),
        rating: String(fields.get('rating') || '') || null, note: String(fields.get('note') || '')})
        .catch(failure => setError(failure.message)).finally(() => setBusy(false))
    }}>
      <label className="check"><input name="favorite" type="checkbox" defaultChecked={existing?.favorite} /> Favorite</label>
      <label className="check"><input name="hidden" type="checkbox" defaultChecked={existing?.hidden} /> Hide from discovery</label>
      <label>Personal rating<select aria-label="Personal rating" name="rating" defaultValue={existing?.rating || ''}>
        <option value="">Unrated</option>{[1, 2, 3, 4, 5].map(number => <option key={number}>{number}</option>)}</select></label>
      <label>Personal note<textarea name="note" defaultValue={existing?.note || ''} /></label>
      <button disabled={busy}>Save personal mark</button>
      {error && <p role="alert" className="inline-error">{error}</p>}
    </form>
  </details>
}

export function TemplateEditor({template, source, library, save}: {template?: PersonalTemplate; source?: string
  library: LibraryState; save: (settings: Record<string, unknown>) => Promise<void>}) {
  const [action, setAction] = useState<'update' | 'duplicate' | 'delete'>('update')
  const [name, setName] = useState(template?.configuration.label || source || '')
  const [description, setDescription] = useState(template?.configuration.rationale || '')
  const [categories, setCategories] = useState(template?.configuration.categories.join(', ') || '')
  const [keyProfiles, setKeyProfiles] = useState(template?.configuration.key_profiles.join(', ') || '')
  const [rating, setRating] = useState(template?.rating || '')
  const [confirmed, confirm] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const csv = (value: string) => value.split(',').map(item => item.trim()).filter(Boolean)
  return <form className="planning-fields" onSubmit={event => {
    event.preventDefault(); setBusy(true); setError('')
    void save({action, name, description, categories: csv(categories), key_profiles: csv(keyProfiles),
      rating: rating || null, expected_revision: library.revision})
      .then(() => {setAction('update');confirm(false)}).catch(e => setError(e.message)).finally(() => setBusy(false))
  }}>
    {template && <label>Template action<select value={action} onChange={event => {
      setAction(event.target.value as typeof action)
      if (event.target.value === 'duplicate') setName(template.configuration.label + ' copy')
      if (event.target.value === 'update') setName(template.configuration.label)
      confirm(false)
    }}><option value="update">Edit details</option><option value="duplicate">Duplicate</option><option value="delete">Delete</option></select></label>}
    {action === 'delete' ? <label className="check"><input type="checkbox" checked={confirmed}
      onChange={event => confirm(event.target.checked)} /> Confirm deletion from the personal library</label> : <>
      <label>Template name<input value={name} required maxLength={120} onChange={event => setName(event.target.value)} /></label>
      <label>Description and rationale<textarea value={description} onChange={event => setDescription(event.target.value)} /></label>
      <label>Category IDs<input value={categories} placeholder="specialist, recovery" onChange={event => setCategories(event.target.value)} /></label>
      <label>Key profile IDs<input value={keyProfiles} onChange={event => setKeyProfiles(event.target.value)} /></label>
      <label>Personal rating<select value={rating} onChange={event => setRating(event.target.value)}>
        <option value="">Unrated</option>{[1, 2, 3, 4, 5].map(number => <option key={number}>{number}</option>)}</select></label>
    </>}
    {error && <p role="alert" className="inline-error">{error}</p>}
    <button className={action === 'delete' ? 'danger' : 'primary'} disabled={busy || action === 'delete' && !confirmed}>
      {!template ? 'Save personal template' : action === 'duplicate' ? 'Duplicate template' : action === 'delete' ? 'Delete template' : 'Save template details'}
    </button>
  </form>
}

export function LibraryPanel({view, data, roster, index, changed}: {view: View; data: LibraryView; roster: Roster
  index: MissionIndex; changed: (value: LibraryState) => Promise<void>}) {
  const library = data.library
  const [tab, setTab] = useState('Templates')
  const [scope, setScope] = useState('global')
  const [preferences, setPreferences] = useState<Preferences>(library.scopes.global || {})
  const [presetId, setPresetId] = useState('')
  const [presetName, setPresetName] = useState('')
  const [weights, setWeights] = useState<Record<string, number>>({})
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  async function run(operation: () => Promise<LibraryState>) {
    setError('');setNotice('');setBusy(true)
    try {await changed(await operation());setNotice('Personal library saved.')}
    catch (failure) {setError(failure instanceof Error ? failure.message : 'Personal library request failed.')}
    finally {setBusy(false)}
  }
  const restore = (item: UserMark) => run(() => api<LibraryState>('/library/marks' + query({expected_revision: library.revision}),
    'PUT', {...item, hidden: false}))
  return <div className="dialog-content">
    <div className="advisor-actions">{['Templates', 'Marks', 'Preferences', 'Custom presets'].map(item =>
      <button key={item} aria-pressed={tab === item} onClick={() => setTab(item)}>{item}</button>)}</div>
    <div className="advisor-actions">
      <a href="/api/library/export" download="infinity-personal-library.json">Export personal library</a>
      <label>Import personal library<input type="file" accept="application/json,.json" disabled={busy} onChange={event => {
        const input = event.currentTarget
        const file = input.files?.[0]
        if (file) void run(async () => api<LibraryState>('/library/import' + query({expected_revision: library.revision}),
          'POST', JSON.parse(await file.text())))
        input.value = ''
      }} /></label>
    </div>
    {error && <p role="alert" className="inline-error">{error}</p>}
    {notice && <p role="status">{notice}</p>}
    {tab === 'Templates' && <>
      {!Object.keys(library.templates).length && <p>Use a block's actions to save its exact composition here.</p>}
      {Object.values(library.templates).map(item => {
        const key = item.army + ':configuration:' + item.configuration.id
        const mark: UserMark = library.marks[key] || {army: item.army, kind: 'configuration', key: item.configuration.id,
          favorite: false, hidden: false, rating: null, note: ''}
        const toggle = (field: 'favorite' | 'hidden') => void run(() =>
          api<LibraryState>('/library/marks' + query({expected_revision: library.revision}), 'PUT', {...mark, [field]: !mark[field]}))
        return <details key={item.id + ':' + item.revision}><summary>{item.configuration.label} · Personal · r{item.revision}</summary>
          <p>{item.army === roster.id ? roster.name : 'Faction ' + item.army} · {item.id}</p>
          {data.warnings[item.id] && <p className="collection-warning">{data.warnings[item.id]}</p>}
          <p>{item.configuration.members.map(member => `${member.quantity}× ${member.label} (${member.profile_id})`).join(' · ')}</p>
          {item.configuration.fireteams.map(team => <p key={team.id}>{team.family_id} · {team.formations.join(' / ')} · {team.member_ids.join(', ')}</p>)}
          <div className="advisor-actions"><button onClick={() => toggle('favorite')}>{mark.favorite ? 'Unfavorite' : 'Favorite template'}</button>
            <button onClick={() => toggle('hidden')}>{mark.hidden ? 'Restore template' : 'Hide template'}</button></div>
          <TemplateEditor template={item} library={library} save={async request => changed(
            await api<LibraryState>('/library/templates/' + item.id, 'PUT', request))} />
        </details>
      })}
    </>}
    {tab === 'Marks' && Object.values(library.marks).map(item => <article className="candidate" key={item.army + item.kind + item.key}>
      <strong>{item.key}</strong><p>{words(item.kind)} · Faction {item.army} · {item.favorite ? 'Favorite · ' : ''}
        {item.hidden ? 'Hidden · ' : ''}{item.rating ? 'Personal rating ' + item.rating : ''}</p><p>{item.note}</p>
      {item.hidden && <button onClick={() => void restore(item)}>Restore hidden configuration</button>}
    </article>)}
    {tab === 'Preferences' && <>
      <label>Preference scope<select aria-label="Preference scope" value={scope} onChange={event => {
        setScope(event.target.value);setPreferences(library.scopes[event.target.value] || {})
      }}><option value="global">Global</option><option value={`army:${roster.id}`}>{roster.name}</option>
        {index.missions.map(m => <option value={'mission:' + m.id} key={m.id}>{m.name}</option>)}
        {index.missions.map(m => <option value={`army:${roster.id}:mission:${m.id}`} key={`army-${m.id}`}>{roster.name} · {m.name}</option>)}
      </select></label>
      <PreferencesEditor key={scope} value={preferences} update={setPreferences} index={index} roster={roster} />
      <button disabled={busy} onClick={() => void run(() => api<LibraryState>('/library/preferences', 'PUT', {...library,
        scopes: {...library.scopes, [scope]: preferences}}))}>Save scope preferences</button>
    </>}
    {tab === 'Custom presets' && <form className="planning-fields" onSubmit={event => {
      event.preventDefault()
      const id = presetId || 'custom-' + crypto.randomUUID()
      void run(async () => {
        const result = await api<LibraryState>('/library/preferences', 'PUT', {...library,
          presets: {...library.presets, [id]: {id, name: presetName, weights}}})
        setPresetId(id)
        return result
      })
    }}>
      <label>Saved custom preset<select value={presetId} onChange={event => {
        const existing = library.presets[event.target.value]
        setPresetId(existing?.id || '');setPresetName(existing?.name || '');setWeights(existing?.weights || {})
      }}><option value="">New preset</option>{Object.values(library.presets).map(item =>
        <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
      <label>Game-plan name<input value={presetName} required maxLength={120} onChange={event => setPresetName(event.target.value)} /></label>
      <Weights capabilities={index.capabilities} weights={weights} update={setWeights} />
      <button disabled={busy}>Save custom game plan</button>
    </form>}
  </div>
}

export function blockTitle(view: View, block: Block) {
  return view.overview.blocks.find(item => item.id === block.id)?.name || block.label || words(block.role)
}
