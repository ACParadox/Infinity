import {useEffect, useRef, useState} from 'react'
import type {FormEvent, ReactNode} from 'react'
import {createRoot} from 'react-dom/client'
import {api, query} from './api'
import type {Action, AdvisorOption, ArmyCodeExport, ArmySummary, Block, BudgetLimits, CollectionMode, CollectionReport, ConfigSelection, LibraryState, LibraryView, MissionIndex, Option, Preview, Proposal, RankedBudget, Roster, Saved, Team, Trooper, UserMark, View} from './api'
import {AdvisorPanel, FitDetails} from './Advisor'
import {Generator} from './Generator'
import {Optimizer} from './Optimizer'
import {Combat} from './Combat'
import {OrderEconomy} from './OrderEconomy'
import {FireteamTactics} from './FireteamTactics'
import {DeploymentPlan} from './DeploymentPlan'
import {Playtests} from './Playtests'
import {CollectionPanel, CollectionPreview, collectionModes} from './Collection'
import {MissionPanel} from './Mission'
import {blockTitle, LibraryPanel, TemplateEditor} from './Personal'
import {Catalog} from './Catalog'
import type {CatalogPosition} from './Catalog'
import {AnalysisPanel} from './Analysis'
import {Workspace} from './Workspace'
import {signed, words} from './display'
import './style.css'

type Review = {title: string; items: {label: string; preview: Preview; apply: () => Promise<unknown>}[]; empty?: string}

function Dialog({title, close, children, wide}: {title: string; close: () => void; children: ReactNode; wide?: boolean}) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => { ref.current?.showModal() }, [])
  return <dialog ref={ref} className={wide ? 'advisor-dialog' : undefined} onCancel={event => { event.preventDefault(); close() }} aria-label={title}>
    <header className="dialog-header"><h2>{title}</h2><button onClick={close} aria-label="Close dialog">×</button></header>
    {children}
  </dialog>
}

function PreviewDetails({value}: {value: Preview}) {
  const {delta, analysis} = value
  return <div className="preview-detail">
    <div className="preview-metrics">
      <div><small>Points</small><strong>{signed(delta.points)}</strong><span>{analysis.points} after</span></div>
      <div><small>SWC spent</small><strong>{signed(delta.swc_spent)}</strong><span>{analysis.swc_spent} after</span></div>
      <div><small>SWC allowance</small><strong>{signed(delta.swc_bonus)}</strong><span>{analysis.swc_limit ?? '—'} after</span></div>
      <div><small>Slots</small><strong>{signed(delta.slots)}</strong><span>{analysis.slots} after</span></div>
    </div>
    {value.blockers.map((issue, index) => <p role="alert" className="inline-error" key={index}>{issue.message}</p>)}
    {analysis.diagnostics.filter(issue => issue.severity === 'unverified').map((issue, index) =>
      <p className="diagnostic unverified" key={index}>{issue.message}</p>)}
    {[
      ['Orders', delta.orders], ['Fireteam allowances', delta.allowances], ['Fireteam levels', delta.team_levels],
      ['Capabilities', delta.capabilities],
    ].map(([label, values]) => Object.keys(values).length ? <details open={label !== 'Capabilities'} key={String(label)}>
      <summary>{String(label)}</summary><p>{Object.entries(values).map(([name, amount]) => words(name) + ' ' + signed(amount)).join(' · ')}</p>
    </details> : null)}
    {!!value.contributions.length && <details open><summary>Contribution to this list</summary>
      <ul>{value.contributions.map(label => <li key={label}>{label}</li>)}</ul></details>}
    {value.tactical && <FitDetails fit={value.tactical} />}
    {value.collection && <CollectionPreview value={value.collection} />}
  </div>
}

function Totals({view}: {view: View}) {
  const {analysis, overview} = view
  return <section className="totals" aria-label="Army totals">
    <div className="metric major"><span>Points</span><strong data-testid="points">{analysis.points}<small> / {overview.points_limit || '—'}</small></strong>
      <small>{overview.points_remaining} remaining</small></div>
    <div className="metric"><span>SWC</span><strong>{analysis.swc_spent}<small> / {analysis.swc_limit ?? '—'}</small></strong>
      <small>{overview.swc_remaining ?? '—'} left · +{analysis.swc_bonus} allowance</small></div>
    <div className="metric"><span>Troop slots</span><strong>{analysis.slots}<small> / {overview.slots_limit || '—'}</small></strong>
      <small>{analysis.groups.map(group => 'G' + group.id + ' ' + group.slots + '/' +
        (overview.group_capacities[group.id - 1] ?? '—')).join(' · ')}</small></div>
    <div className="metric"><span>Fireteam allowances</span><div className="allowances">
      {Object.entries(overview.allowances).map(([name, max]) => <span key={name}>{words(name)} <b>{analysis.allowances_used[name] ?? 0}{max === null ? '' : '/' + max}</b></span>)}
    </div></div>
    <div className="metric validation"><span>List status</span><strong data-testid="validation-status">
      <i className={'dot ' + analysis.status} />{analysis.status === 'valid-for-supported-rules' ? 'Ready' : words(analysis.status)}</strong>
      <small>Standard 300 · N5.3</small></div>
  </section>
}

function App() {
  const [armies, setArmies] = useState<ArmySummary[]>([])
  const [saved, setSaved] = useState<Saved[]>([])
  const [view, setView] = useState<View | null>(null)
  const [roster, setRoster] = useState<Roster | null>(null)
  const [position, setPosition] = useState<CatalogPosition>({category: '', group: 1})
  const [review, setReview] = useState<Review | null>(null)
  const [reviewIndex, setReviewIndex] = useState(0)
  const [message, setMessage] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [folder, setFolder] = useState(true)
  const [form, setForm] = useState<'create' | 'rename' | 'duplicate' | 'delete' | null>(null)
  const [name, setName] = useState('')
  const [armyId, setArmyId] = useState(103)
  const [variantBlock, setVariantBlock] = useState<Block | null>(null)
  const [variantOptIn, setVariantOptIn] = useState(false)
  const [advisor, setAdvisor] = useState(false)
  const [nextFirst, setNextFirst] = useState(false)
  const [missionOpen, setMissionOpen] = useState(false)
  const [libraryOpen, setLibraryOpen] = useState(false)
  const [playtestsOpen,setPlaytestsOpen]=useState(false)
  const [templateBlock, setTemplateBlock] = useState<Block | null>(null)
  const [libraryData, setLibraryData] = useState<LibraryView | null>(null)
  const [missionIndex, setMissionIndex] = useState<MissionIndex | null>(null)
  const [collectionBody, setCollectionBody] = useState<string | null>(null)
  const [checklist, setChecklist] = useState<CollectionReport | null>(null)
  const [initialMode, setInitialMode] = useState<CollectionMode | ''>('')
  const [armyImport, setArmyImport] = useState(false)
  const [armyInput, setArmyInput] = useState('')
  const [armyExport, setArmyExport] = useState<ArmyCodeExport | null>(null)
  const [generatorOpen, setGeneratorOpen] = useState(false)
  const [optimizerOpen, setOptimizerOpen] = useState(false)
  const [combatOpen, setCombatOpen] = useState(false)
  const [economyOpen,setEconomyOpen] = useState(false)
  const [fireteamTacticsOpen,setFireteamTacticsOpen] = useState(false)
  const [deploymentOpen,setDeploymentOpen] = useState(false)
  const importInput = useRef<HTMLInputElement>(null)
  const catalogRef = useRef<HTMLDivElement>(null)

  function show(result: View) {
    if (view?.id !== result.id) setChecklist(null)
    setView(result)
    setFolder(false)
    localStorage.setItem('infinity-active-list', result.id)
  }

  useEffect(() => {
    api<LibraryView>('/library').then(setLibraryData).catch(error => setMessage(error.message))
    api<MissionIndex>('/missions').then(setMissionIndex).catch(error => setMessage(error.message))
    api<ArmySummary[]>('/armies').then(setArmies).catch(error => setMessage(error.message))
    api<Saved[]>('/lists').then(lists => {
      setSaved(lists)
      const last = localStorage.getItem('infinity-active-list')
      if (last && lists.some(item => item.id === last)) api<View>('/lists/' + last).then(show).catch(error => setMessage(error.message))
    }).catch(error => setMessage(error.message))
  }, [])
  const activeArmy = view?.draft.army_id
  const activeList = view?.id
  const listRevision = view?.draft.revision
  const inventoryRevision = view?.collection.inventory_revision
  useEffect(() => {
    if (!activeArmy) return
    let current = true
    api<Roster>('/armies/' + activeArmy).then(value => { if (current) setRoster(value) })
      .catch(error => { if (current) setMessage(error.message) })
    return () => { current = false }
  }, [activeArmy])

  useEffect(() => {
    let current = true
    if (activeList) api<CollectionReport>('/lists/' + activeList + '/collection').then(value => {
      if (current) setChecklist(value)
    }).catch(error => { if (current) setMessage(error.message) })
    return () => {current = false}
  }, [activeList, listRevision, inventoryRevision])

  async function run(operation: () => Promise<unknown>) {
    setMessage(''); setNotice(''); setBusy(true)
    try { await operation() }
    catch (error) { setMessage(error instanceof Error ? error.message : 'The operation failed.') }
    finally { setBusy(false) }
  }
  async function refresh() {
    if (view) show(await api<View>('/lists/' + view.id))
    setSaved(await api<Saved[]>('/lists'))
  }
  async function updateLibrary(library: LibraryState) {
    setLibraryData(previous => ({library, warnings: previous?.warnings || {}}))
    const [fresh, index] = await Promise.all([api<LibraryView>('/library'), api<MissionIndex>('/missions')])
    setLibraryData(fresh)
    setMissionIndex(index)
  }
  async function saveMark(item: UserMark) {
    if (!libraryData) return
    await updateLibrary(await api<LibraryState>('/library/marks' + query({expected_revision: libraryData.library.revision}), 'PUT', item))
  }
  function openReview(content: Review) {
    setReviewIndex(0); setReview(content)
  }
  function options(title: string, available: Option[]) {
    openReview({title, items: available.map(item => ({
      label: item.label, preview: item.preview, apply: () => api<Preview>('/lists/' + view?.id + '/edits', 'POST', item.edit),
    })), empty: 'No compatible edit is available for this selection.'})
  }
  function edit(action: Action, title: string) {
    if (!view) return
    void run(async () => options(title, await api<Option[]>('/lists/' + view.id + '/workspace-preview', 'POST',
      {...action, expected_revision: view.draft.revision})))
  }
  function choose(request: ConfigSelection, title: string) {
    if (!view) return
    void run(async () => {
      const path = '/lists/' + view.id
      const stamped = {...request, expected_inventory_revision: view.collection.inventory_revision}
      const preview = await api<Preview>(path + '/configuration-preview', 'POST', stamped)
      openReview({title, items: [{label: title, preview,
        apply: () => api<Preview>(path + '/configuration-edits', 'POST', stamped)}]})
    })
  }
  function proposals(title: string, result: Proposal[], empty?: string) {
    if (!view) return
    openReview({title, empty, items: result.map(option => ({
      label: (option.replacement_profile ? roster?.profiles[option.replacement_profile]?.name + ' · ' : '')
        + option.explanation,
      preview: option.preview, apply: () => api<Preview>('/lists/' + view.id + '/edits', 'POST', option.edit),
    }))})
  }
  function reviewAdvisor(result: AdvisorOption[], title: string, empty?: string) {
    if (!view) return
    setAdvisor(false)
    openReview({title, empty, items: result.flatMap(item => item.edit && item.preview ? [{
      label: [item.members.map(id => roster?.profiles[id]?.name).filter(Boolean).join(' → '), item.title, item.limitation]
        .filter(Boolean).join(' · '), preview: item.preview,
      apply: () => api<Preview>('/lists/' + view.id + '/edits', 'POST', item.edit),
    }] : [])})
  }
  function budget(mode: string, amount: string, block?: Block, member?: Trooper, limits?: BudgetLimits) {
    if (!view) return
    void run(async () => {
      const result = await api<RankedBudget>('/lists/' + view.id + '/advisor/budget', 'POST', {
        mode, amount: amount || '0', block_id: block?.id, trooper_id: member?.id, ...limits,
      })
      reviewAdvisor(result.options, 'Curated budget adjustments', result.coverage || undefined)
    })
  }
  function extend(team: Team) {
    if (!view) return
    void run(async () => proposals('Core member suggestions', await api<Proposal[]>('/lists/' + view.id +
      '/core-extensions/' + encodeURIComponent(team.id)), 'No legal addition improves the tracked capabilities or Fireteam level.'))
  }
  function browse(next: CatalogPosition) {
    setPosition(next)
    catalogRef.current?.scrollIntoView({block: 'nearest'})
  }
  function changeContext(key: 'exposed_lieutenant' | 'expensive_primary', value: string) {
    if (!view) return
    void run(async () => {
      show(await api<View>('/lists/' + view.id + '/context', 'PUT', {expected_revision: view.draft.revision,
        context: {exposed_lieutenant: view.draft.exposed_lieutenant, expensive_primary: view.draft.expensive_primary,
          [key]: value || null}}))
    })
  }
  function history(direction: 'undo' | 'redo') {
    if (!view) return
    void run(async () => show(await api<View>('/lists/' + view.id + '/' + direction, 'POST',
      {expected_revision: view.draft.revision})))
  }
  function folderOpen() {
    setFolder(true)
    void run(async () => setSaved(await api<Saved[]>('/lists')))
  }
  function prepare(kind: typeof form) {
    setForm(kind)
    if (kind === 'create') setInitialMode('')
    setName(kind === 'rename' ? view?.draft.name || '' : kind === 'duplicate' ? (view?.draft.name || 'List') + ' copy' : '')
  }
  function saveForm(event: FormEvent) {
    event.preventDefault()
    void run(async () => {
      if (form === 'create') {
        show(await api<View>('/lists', 'POST', {army_id: armyId, name: name.trim() || 'Untitled list', collection_mode: initialMode || undefined}))
        setPosition({category: '', group: 1})
      } else if (view && form === 'delete') {
        await api('/lists/' + view.id + query({expected_revision: view.draft.revision}), 'DELETE')
        setView(null); setFolder(true); localStorage.removeItem('infinity-active-list')
      } else if (view && form) {
        show(await api<View>('/lists/' + view.id + (form === 'duplicate' ? '/duplicate' : ''),
          form === 'duplicate' ? 'POST' : 'PATCH', {name, expected_revision: view.draft.revision}))
      }
      setForm(null)
      setSaved(await api<Saved[]>('/lists'))
    })
  }
  function download() {
    if (!view) return
    void run(async () => {
      const data = await api<unknown>('/lists/' + view.id + '/export')
      const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'}))
      const link = document.createElement('a')
      link.href = url
      link.download = (view.draft.name || 'infinity-list').replace(/[^\w.-]+/g, '-') + '.json'
      link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000)
    })
  }
  function openArmyExport() {
    if (!view) return
    void run(async () => setArmyExport(await api<ArmyCodeExport>('/lists/' + view.id + '/export/army')))
  }
  function copyText() {
    if (!view) return
    void run(async () => {
      const response = await fetch('/api/lists/' + view.id + '/export/text')
      if (!response.ok) throw new Error('Readable export requires a list on the active snapshot.')
      const text = await response.text()
      try { await navigator.clipboard.writeText(text); setNotice('List copied to clipboard.') }
      catch {
        const url = URL.createObjectURL(new Blob([text], {type: 'text/plain'}))
        const link = document.createElement('a')
        link.href = url; link.download = 'infinity-list.txt'; link.click()
        setTimeout(() => URL.revokeObjectURL(url), 1000)
        setNotice('Text export downloaded.')
      }
    })
  }
  const reviewed = review?.items[reviewIndex]
  const stale = view?.analysis.diagnostics.some(issue => issue.code === 'snapshot-or-format')
  const matchingRoster = roster && view && roster.id === view.draft.army_id ? roster : null
  return <>
    <header className="masthead">
      <div className="brand"><div className="brand-mark" aria-hidden="true">∞</div>
        <div><div className="brand-name">INFINITY<span> / </span>LIST BUILDER</div><div className="brand-sub">Army planning workspace</div></div></div>
      <nav aria-label="List controls">
        <button onClick={folderOpen}>Saved lists</button><button onClick={() => prepare('create')}>+ New list</button>
        <button onClick={() => importInput.current?.click()}>Import JSON</button>
        <button onClick={() => {setArmyInput('');setArmyImport(true)}}>Import Army code</button>
        <input ref={importInput} type="file" accept="application/json,.json" hidden onChange={event => {
          const file = event.target.files?.[0]
          event.target.value = ''
          if (file) void run(async () => {
            show(await api<View>('/lists/import', 'POST', JSON.parse(await file.text())))
            setSaved(await api<Saved[]>('/lists'))
          })
        }} />
      </nav>
    </header>
    <main>
      {view && !folder ? <>
        <section className="list-heading"><div><p className="eyebrow">{matchingRoster?.name || 'Army list'} <span> / </span> Standard format</p>
          <h1>{view.draft.name || 'Untitled list'}</h1></div>
          <div className="list-actions">
            <button disabled={busy || !view.saved.can_undo} onClick={() => history('undo')}>Undo</button>
            <button disabled={busy || !view.saved.can_redo} onClick={() => history('redo')}>Redo</button>
            <button disabled={stale} onClick={copyText}>Copy text</button><button onClick={download}>Export JSON</button>
            <button disabled={stale || busy || !matchingRoster} onClick={() => setGeneratorOpen(true)}>Generate lists</button>
            <button disabled={stale || busy || !matchingRoster} onClick={() => setOptimizerOpen(true)}>Optimize list</button>
            <button disabled={stale || busy || !matchingRoster} onClick={() => setCombatOpen(true)}>Compare gunfighters</button>
            <button disabled={stale || busy || !matchingRoster} onClick={()=>setEconomyOpen(true)}>Order economy</button>
            <button disabled={stale || busy || !matchingRoster} onClick={()=>setFireteamTacticsOpen(true)}>Fireteam tactics</button>
            <button disabled={stale || busy || !matchingRoster} onClick={()=>setDeploymentOpen(true)}>Deployment plan</button>
            <button disabled={stale || busy || !matchingRoster} onClick={()=>setPlaytestsOpen(true)}>Playtest results</button>
            <button disabled={stale || busy} onClick={openArmyExport}>Export Army code</button>
            <details className="list-menu"><summary>Manage</summary><div>
              <button onClick={() => prepare('rename')}>Rename</button><button onClick={() => prepare('duplicate')}>Duplicate list</button>
              <button onClick={() => prepare('delete')}>Delete list</button></div></details>
          </div>
        </section>
        <Totals view={view} />
        {stale ? <div className="stale"><h2>Roster revalidation required</h2>
          <p>This list was saved against snapshot <span className="mono">{view.draft.snapshot_revision}</span>. Its original profile IDs are preserved. Open it with that snapshot to edit or export readable text.</p>
          <ul>{view.draft.troopers.map(item => <li key={item.id}>{item.profile_id} · Group {item.group}</li>)}</ul></div> :
          matchingRoster && <div className="three-panels">
            <div ref={catalogRef}><Catalog key={view.id} view={view} roster={matchingRoster}
              position={position} setPosition={setPosition} choose={choose} edit={edit} library={libraryData?.library} saveMark={saveMark} /></div>
            <Workspace view={view} roster={matchingRoster} action={edit} browse={browse} extend={extend}
              collection={checklist} assign={setCollectionBody}
              saveTemplate={setTemplateBlock}
              variants={block => { setVariantBlock(block); setVariantOptIn(false) }}
              budget={(block, member, mode) => budget(mode, '0', block, member)} />
            <AnalysisPanel key={view.id} view={view} roster={matchingRoster} budget={(mode, amount, limits) => budget(mode, amount, undefined, undefined, limits)} context={changeContext}
              advisor={() => {setNextFirst(false);setAdvisor(true)}}
              collection={() => setCollectionBody('')}
              mission={() => setMissionOpen(true)} library={() => setLibraryOpen(true)}
              validate={() => void run(async () => show(await api<View>('/lists/' + view.id + '/analysis?complete=true')))} />
          </div>}
      </> : <section className="library">
        <div className="library-intro"><span className="eyebrow">Infinity · N5.3</span><h1>Army lists</h1>
          <button className="primary" onClick={() => prepare('create')}>Create a list</button></div>
        <div className="library-lists"><h2>Saved on this computer</h2>
          {saved.map(item => <button key={item.id} className="saved-card" onClick={() => void run(async () => {
            show(await api<View>('/lists/' + item.id)); setPosition({category: '', group: 1})
          })}><span><strong>{item.name || 'Untitled list'}</strong><small>{armies.find(a => a.id === item.army_id)?.name}</small></span>
            <span>{new Date(item.modified_at).toLocaleDateString()} →</span></button>)}
          {!saved.length && <p className="muted">Your lists will appear here as you build them.</p>}
        </div>
      </section>}
    </main>
    {busy && <div className="busy" role="status">Checking…</div>}
    {(message || notice) && <div className={'toast' + (message ? ' error' : '')} role={message ? 'alert' : 'status'}>
      {message || notice}<button onClick={() => {setMessage('');setNotice('')}} aria-label="Dismiss message">×</button></div>}
    {armyImport && <Dialog title="Import Infinity Army code" close={() => setArmyImport(false)}>
      <form className="dialog-content" onSubmit={event => {
        event.preventDefault()
        void run(async () => {
          show(await api<View>('/lists/import/army', 'POST', {code: armyInput}))
          setSaved(await api<Saved[]>('/lists')); setArmyImport(false)
          setPosition({category: '', group: 1})
          setNotice('Army roster imported. Review the list and rebuild Fireteams as needed.')
        })
      }}>
        <label>Army code or official list URL<textarea autoFocus required value={armyInput}
          onChange={event => setArmyInput(event.target.value)} rows={5} maxLength={32768} /></label>
        <p>Imports a new standard 300-point roster on the active snapshot. No default purchases are added.
          Fireteams, collection approvals, and other application metadata are not in the code.</p>
        <div className="dialog-actions"><button type="button" onClick={() => setArmyImport(false)}>Cancel</button>
          <button type="submit" className="primary" disabled={busy || !armyInput.trim()}>Import roster</button></div>
      </form>
    </Dialog>}
    {generatorOpen && view && matchingRoster && <Dialog title="Automatic list generation" wide close={() => setGeneratorOpen(false)}>
      <Generator key={view.id + ':' + view.draft.revision} view={view} roster={matchingRoster} save={async (draft, empty, allowTentative) => {
        const result = await api<View>('/lists/' + view.id + '/generate/save', 'POST', {
          expected_revision: view.draft.revision, expected_inventory_revision: view.collection.inventory_revision, empty, allow_tentative: allowTentative, draft})
        show(result); setGeneratorOpen(false); setSaved(await api<Saved[]>('/lists'))
      }} />
    </Dialog>}
    {playtestsOpen && view && matchingRoster && <Dialog title="Playtest results and learning" wide close={()=>setPlaytestsOpen(false)}>
      <Playtests key={view.id+':'+view.draft.revision} view={view} currentRoster={matchingRoster} changed={updateLibrary}/>
    </Dialog>}
    {deploymentOpen && view && matchingRoster && <Dialog title="Deployment and three-round game plan" wide close={()=>setDeploymentOpen(false)}>
      <DeploymentPlan key={view.id+':'+view.draft.revision} view={view} save={async notes=>{
        show(await api<View>('/lists/'+view.id+'/mission','PUT',{expected_revision:view.draft.revision,notes}))
        setDeploymentOpen(false)
      }}/>
    </Dialog>}
    {fireteamTacticsOpen && view && matchingRoster && <Dialog title="Fireteam tactical evaluation" wide close={()=>setFireteamTacticsOpen(false)}>
      <FireteamTactics key={view.id+':'+view.draft.revision} view={view}/>
    </Dialog>}
    {economyOpen && view && matchingRoster && <Dialog title="Combat Group and Order economy" wide close={()=>setEconomyOpen(false)}>
      <OrderEconomy key={view.id+':'+view.draft.revision} view={view}/>
    </Dialog>}
    {combatOpen && view && matchingRoster && <Dialog title="Gunfighter evaluation" wide close={() => setCombatOpen(false)}>
      <Combat key={view.id + ':' + view.draft.revision} view={view} />
    </Dialog>}
    {optimizerOpen && view && matchingRoster && <Dialog title="Whole-list optimization" wide close={() => setOptimizerOpen(false)}>
      <Optimizer key={view.id + ':' + view.draft.revision} view={view} save={async (draft, request) => {
        const result = await api<View>('/lists/' + view.id + '/optimize/save', 'POST', {draft, request})
        show(result); setOptimizerOpen(false); setSaved(await api<Saved[]>('/lists'))
      }} />
    </Dialog>}
    {armyExport && <Dialog title="Infinity Army code" close={() => setArmyExport(null)}>
      <div className="dialog-content">
        <p>{armyExport.points} points · {armyExport.swc_spent} SWC spent · {armyExport.swc_bonus} SWC bonus · {armyExport.slots} slots</p>
        <label>Army code<textarea readOnly value={armyExport.code} rows={5} onFocus={event => event.target.select()} /></label>
        {armyExport.warnings.map(warning => <p key={warning}>{warning}</p>)}
        <div className="dialog-actions">
          <button onClick={() => void run(async () => {
            await navigator.clipboard.writeText(armyExport.code);setNotice('Army code copied.')
          })}>Copy Army code</button>
          <a href={armyExport.url} target="_blank" rel="noopener noreferrer">Open in official Army</a>
        </div>
      </div>
    </Dialog>}
    {form && <Dialog title={form === 'create' ? 'Create army list' : words(form) + ' list'} close={() => setForm(null)}>
      <form className="dialog-content" onSubmit={saveForm}>
        {form === 'delete' ? <p>Delete {view?.draft.name || 'this list'} and its local edit history?</p> :
          <label>List name<input autoFocus value={name} onChange={event => setName(event.target.value)} maxLength={120} /></label>}
        {form === 'create' && <label>Faction<select aria-label="Faction" value={armyId} onChange={event => setArmyId(Number(event.target.value))}>
          {armies.map(army => <option key={army.id} value={army.id}>{army.name}{army.status === "partial" ? " (provisional)" : army.status === "stale" ? " (stale)" : ""}</option>)}
        </select></label>}
        {form === 'create' && <label>Collection mode<select aria-label="Initial collection mode" value={initialMode}
          onChange={event => setInitialMode(event.target.value as CollectionMode | '')}>
          <option value="">Use preferences</option>
          {Object.entries(collectionModes).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select></label>}
        <div className="dialog-actions"><button type="button" onClick={() => setForm(null)}>Cancel</button>
          <button type="submit" disabled={busy} className={form === 'delete' ? 'danger' : 'primary'}>
            {form === 'create' ? 'Create list' : form === 'delete' ? 'Confirm delete' : 'Save'}</button></div>
      </form>
    </Dialog>}
    {variantBlock && view && <Dialog title="Curated block variants" close={() => setVariantBlock(null)}>
      <div className="dialog-content"><label className="check"><input type="checkbox" checked={variantOptIn}
        onChange={event => setVariantOptIn(event.target.checked)} /> Include conditional and tentative choices</label>
        <button className="primary" onClick={() => void run(async () => {
          const changes = await api<Option[]>('/lists/' + view.id + '/variants/' + encodeURIComponent(variantBlock.id) +
            query({opt_in: variantOptIn}))
          setVariantBlock(null); options('Curated block variants', changes)
        })}>Load variant previews</button>
      </div>
    </Dialog>}
    {advisor && view && matchingRoster && <Dialog title="Tactical advisor" close={() => setAdvisor(false)} wide>
      <AdvisorPanel view={view} roster={matchingRoster} saved={saved} review={reviewAdvisor} nextFirst={nextFirst}
        savePreferences={async (omissions, protectedIds) => show(await api<View>('/lists/' + view.id + '/advisor/preferences', 'PUT', {
          expected_revision: view.draft.revision, omissions, protected: protectedIds,
        }))} />
    </Dialog>}
    {collectionBody !== null && view && <Dialog title="Miniature collection" close={() => setCollectionBody(null)} wide>
      <CollectionPanel view={view} report={checklist} initialBody={collectionBody} refresh={refresh}
        save={async command => show(await api<View>('/lists/' + view.id + '/collection', 'PUT', {
          ...command, expected_revision: view.draft.revision, expected_inventory_revision: view.collection.inventory_revision,
        }))} />
    </Dialog>}
    {missionOpen && view && matchingRoster && missionIndex && <Dialog title="Mission planning" close={() => setMissionOpen(false)} wide>
      <MissionPanel view={view} roster={matchingRoster} saved={saved} index={missionIndex}
        next={() => {setMissionOpen(false);setNextFirst(true);setAdvisor(true)}}
        save={async update => show(await api<View>('/lists/' + view.id + '/mission', 'PUT', {...update, expected_revision: view.draft.revision}))} />
    </Dialog>}
    {libraryOpen && view && matchingRoster && libraryData && missionIndex && <Dialog title="Personal library" close={() => setLibraryOpen(false)} wide>
      <LibraryPanel view={view} roster={matchingRoster} data={libraryData} index={missionIndex} changed={updateLibrary} />
    </Dialog>}
    {templateBlock && view && libraryData && <Dialog title="Save personal block" close={() => setTemplateBlock(null)}>
      <div className="dialog-content"><TemplateEditor source={blockTitle(view, templateBlock)} library={libraryData.library}
        save={async request => {
          await updateLibrary(await api<LibraryState>('/lists/' + view.id + '/library/' + encodeURIComponent(templateBlock.id) +
            query({list_revision: view.draft.revision}), 'POST', request))
          setTemplateBlock(null);setNotice('Personal block saved.')
        }} /></div>
    </Dialog>}
    {review && <Dialog title={review.title} close={() => setReview(null)}>
      <div className="dialog-content">
        {review.items.length > 1 && <label>Choose explicit change<select aria-label="Choose explicit change" value={reviewIndex}
          onChange={event => setReviewIndex(Number(event.target.value))}>
          {review.items.map((item, index) => <option key={index} value={index}>
            {item.preview.accepted ? '' : 'Unavailable · '}{item.label}
          </option>)}
        </select></label>}
        {reviewed ? <><p className="review-label">{reviewed.label}</p><PreviewDetails value={reviewed.preview} /></> :
          <p className="empty">{review.empty || 'No eligible change was found.'}</p>}
        {message && <p role="alert" className="inline-error">{message}</p>}
        <div className="dialog-actions"><button onClick={() => setReview(null)}>Cancel</button>
          {reviewed && <button className="primary" disabled={busy || !reviewed.preview.accepted} onClick={() => void run(async () => {
            await reviewed.apply()
            setReview(null)
            await refresh()
          })}>Apply change</button>}</div>
      </div>
    </Dialog>}
  </>
}

createRoot(document.getElementById('root')!).render(<App />)
