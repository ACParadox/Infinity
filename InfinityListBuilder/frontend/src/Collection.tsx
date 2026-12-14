import {useEffect, useState} from 'react'
import {api, query} from './api'
import type {CollectionCommand, CollectionCoverage, CollectionDelta, CollectionMode, CollectionReport, CollectionSummary, InventoryView, ModelChoice, View} from './api'
import {words} from './display'

export const collectionModes: Record<CollectionMode, string> = {
  unrestricted: 'Unrestricted',
  'owned-only': 'Owned only',
  'approved-proxy': 'Owned or approved proxy',
}

const statuses: Record<string, string> = {
  exact: 'Exact owned', proxy: 'Approved proxy', conditional: 'Conditional proxy', conflict: 'Model conflict',
  missing: 'Missing model', unapproved: 'Proxy needs approval', unknown: 'Unconfirmed ownership',
}

export function CollectionStatus({value}: {value: CollectionSummary}) {
  return <span className={'collection-state ' + value.status}>{statuses[value.status]}
    {value.missing > 0 && ` · ${value.missing} unresolved`}</span>
}

export function CollectionPreview({value}: {value: CollectionDelta}) {
  return <details className="collection-preview" open={value.blocked}>
    <summary>Physical collection · <CollectionStatus value={value.summary} /></summary>
    {value.message && <p role="alert" className="collection-warning">{value.message} Review the checklist or change collection mode.</p>}
    {value.changes.map(item => <p key={item.id}><strong>{item.name}</strong> · {item.before || '—'} → {item.after || '—'}
      {' · '}{statuses[item.state] || words(item.state)}{item.reason && ' · ' + item.reason}</p>)}
    {!!value.unresolved.length && <details open={value.blocked}><summary>Unresolved physical bodies</summary>
      {value.unresolved.map(item => <p key={item.body.id}>{item.body.name} · {item.body.profile_id} · {item.reason}</p>)}
    </details>}
    {!value.changes.length && <p>Existing miniature assignments are retained.</p>}
    {value.notices.map(notice => <p key={notice} className="collection-warning">{notice}</p>)}
  </details>
}

export function CollectionPanel({view, report, initialBody, save, refresh}: {
  view: View; report: CollectionReport | null; initialBody: string; save: (command: CollectionCommand) => Promise<void>;
  refresh: () => Promise<void>;
}) {
  const [tab, setTab] = useState<'Checklist' | 'Inventory' | 'Coverage'>('Checklist')
  const [coverage, setCoverage] = useState<CollectionCoverage | null>(null)
  const [body, setBody] = useState(initialBody)
  const [models, setModels] = useState<ModelChoice[]>([])
  const [model, setModel] = useState('')
  const [inventory, setInventory] = useState<InventoryView | null>(null)
  const [inventoryFilter, setInventoryFilter] = useState('')
  const [shown, setShown] = useState(30)
  const [missingOnly, setMissingOnly] = useState(false)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [notice, setNotice] = useState('')
  const base = '/lists/' + view.id + '/collection'
  const settings = view.draft.collection
  const revision = view.collection.inventory_revision
  const selected = report?.items.find(item => item.body.id === body)
  const selectedModel = models.find(item => item.model_id === model)
  const canUse = selectedModel && (selectedModel.tier === 'exact' || settings.mode !== 'owned-only' &&
    (selectedModel.approval === 'approved' || settings.local_approvals.includes(selectedModel.mapping_id || '')) &&
    (selectedModel.tier !== 'C' || settings.allow_conditional))
  const physical = report?.summary || view.collection

  async function run(operation: () => Promise<unknown>) {
    setBusy(true); setMessage(''); setNotice('')
    try { await operation() }
    catch (error) { setMessage(error instanceof Error ? error.message : 'Collection request failed.') }
    finally { setBusy(false) }
  }

  useEffect(() => {
    let current = true
    setModels([])
    if (body) api<ModelChoice[]>(base + '/choices' + query({body})).then(value => {
      if (current) setModels(value)
    }).catch(error => { if (current) setMessage(error.message) })
    return () => { current = false }
  }, [base, body, revision, view.draft.revision])

  function inspection() {
    setTab('Inventory')
    void run(async () => setInventory(await api<InventoryView>('/collection/inventory')))
  }
  function inspectCoverage() {
    setTab('Coverage')
    setCoverage(null)
    void run(async () => setCoverage(await api<CollectionCoverage>('/collection/coverage/' + view.draft.army_id)))
  }
  function change(command: CollectionCommand) {
    void run(async () => {
      await save(command)
      setNotice(command.action === 'approve' ? 'Proxy approval saved for this list.' : 'Collection preference saved.')
    })
  }

  const ordered = (report?.items || []).filter(item => !missingOnly || !item.choice).sort((a, b) =>
    a.body.group - b.body.group || (a.body.block_id || '').localeCompare(b.body.block_id || '') ||
    a.body.trooper_id.localeCompare(b.body.trooper_id) || Number(a.body.kind !== 'primary') - Number(b.body.kind !== 'primary'))
  const groups = [...new Set(ordered.map(item => item.body.group))]
  const inventoryRows = inventory?.inventory.models.filter(item =>
    [item.name, item.id, ...item.collections, item.shared_pool, item.ownership].join(' ').toLowerCase().includes(inventoryFilter.trim().toLowerCase()))
  const allocated = new Map<string, number>()
  for (const item of report?.items || []) if (item.choice) {
    const pool = item.choice.pool_id
    allocated.set(pool, (allocated.get(pool) || 0) + 1)
  }

  return <div className="dialog-content collection-panel">
    <div className="advisor-actions" aria-label="Collection views">
      <button aria-pressed={tab === 'Checklist'} onClick={() => setTab('Checklist')}>Checklist</button>
      <button aria-pressed={tab === 'Inventory'} onClick={inspection}>Inventory</button>
      <button aria-pressed={tab === 'Coverage'} onClick={inspectCoverage}>Faction coverage</button>
    </div>
    {message && <p role="alert" className="inline-error">{message}</p>}
    {notice && <p role="status">{notice}</p>}
    {tab === 'Checklist' && <>
      <div className="advisor-controls">
        <label>Collection mode<select aria-label="Collection mode" disabled={busy} value={settings.mode}
          onChange={event => change({action: 'mode', mode: event.target.value as CollectionMode})}>
          {Object.entries(collectionModes).map(([value, label]) => <option value={value} key={value}>{label}</option>)}
        </select></label>
        <label className="check"><input type="checkbox" disabled={busy} checked={settings.allow_conditional}
          onChange={event => change({action: 'mode', allow_conditional: event.target.checked})} /> Allow approved Tier C proxies</label>
        <label className="check"><input type="checkbox" checked={missingOnly}
          onChange={event => setMissingOnly(event.target.checked)} /> Unresolved bodies only</label>
      </div>
      <p><strong>{physical.required} required physical bodies</strong> · {physical.exact} exact · {physical.proxies} approved proxies ·
        {' '}{physical.conditional} conditional · {physical.missing} unresolved · {physical.remaining_compatible} unused compatible bodies</p>
      {report?.notices.map(item => <p key={item} className="collection-warning">{item}</p>)}
      <div className="advisor-actions">
        <a href={'/api' + base + '/checklist'} download="miniature-checklist.txt">Export miniature checklist</a>
        <button onClick={() => void run(async () => {
          const response = await fetch('/api' + base + '/checklist')
          if (!response.ok) throw new Error('Checklist export is unavailable.')
          await navigator.clipboard.writeText(await response.text()); setNotice('Checklist copied.')
        })}>Copy checklist</button>
      </div>
      {selected && <section className="collection-assignment" aria-label="Manual assignment">
        <h3>Assign miniature · {selected.body.name}</h3>
        <p>{selected.body.profile_id} · {words(selected.body.kind)} · S{selected.body.silhouette} · {
          selected.choice ? `${selected.choice.name} [${selected.choice.model_id}]` : selected.reason}</p>
        <label>Physical miniature<select aria-label="Physical miniature" value={model} onChange={event => setModel(event.target.value)}>
          <option value="">Choose compatible model</option>
          {models.map(item => <option value={item.model_id} key={item.model_id}>
            {item.name} [{item.model_id}] · {item.tier === 'exact' ? 'Exact' : 'Tier ' + item.tier + ' · ' + (
              settings.local_approvals.includes(item.mapping_id || '') ? 'Approved locally' : words(item.approval))}
            {item.assigned_to && item.assigned_to !== body ? ' · allocated elsewhere' : ''}
          </option>)}
        </select></label>
        {selectedModel && <p>{selectedModel.caveat || 'Exact owned identity and silhouette match.'} · {selectedModel.source}</p>}
        {!models.length && <p>No compatible confirmed bodies found.</p>}
        <div className="advisor-actions">
          <button disabled={busy || !canUse} onClick={() => change({action: 'assign', body_id: body, model_id: model})}>Assign and lock</button>
          {selected.locked && <button disabled={busy} onClick={() => change({action: 'unlock', body_id: body})}>Unlock assignment</button>}
          <button disabled={busy} onClick={() => {
            setModel(''); change({action: 'reset', body_id: body})
          }}>Reset to automatic</button>
          {selectedModel?.mapping_id && selectedModel.approval !== 'approved' && (
            settings.local_approvals.includes(selectedModel.mapping_id)
              ? <button disabled={busy} onClick={() => change({action: 'revoke', body_id: body, mapping_id: selectedModel.mapping_id!})}>Revoke local approval</button>
              : <button disabled={busy} onClick={() => change({action: 'approve', body_id: body, mapping_id: selectedModel.mapping_id!})}>Approve proxy locally</button>
          )}
        </div>
      </section>}
      {groups.map(group => <section key={group} aria-label={'Checklist Group ' + group}>
        <h3>Group {group}</h3>
        {[...new Set(ordered.filter(item => item.body.group === group).map(item => item.body.block_id))].map(block =>
          <details key={block || 'independent'} open>
            <summary>{view.overview.blocks.find(item => item.id === block)?.name || 'Independent'}</summary>
            {ordered.filter(item => item.body.group === group && item.body.block_id === block).map(item =>
              <div className="collection-row" key={item.body.id}>
                <div><strong>1× {item.body.name}</strong><p>{item.body.profile_id} · {words(item.body.kind)} · S{item.body.silhouette}</p></div>
                <div>{item.choice?.name || statuses[item.status]} {item.locked && '· Locked'}
                  {item.choice && <p>{statuses[item.status]} · {item.choice.model_id}</p>}
                  {item.reason && <p>{item.reason}</p>}</div>
                <button aria-label={'Assign ' + item.body.name} onClick={() => {setBody(item.body.id);setModel(item.choice?.model_id || '')}}>
                  Assign</button>
              </div>)}
          </details>)}
      </section>)}
      {!ordered.length && report && <p>{missingOnly ? 'Every required body is represented.' : 'Add a purchase to build the miniature checklist.'}</p>}
      {!!Object.keys(report?.unused || {}).length && <details><summary>Unused compatible pools</summary>
        {Object.entries(report?.unused || {}).map(([pool, count]) => <p key={pool}>{pool} · {count}</p>)}</details>}
    </>}
    {tab === 'Coverage' && <section aria-label="Faction collection coverage">
      <h3>Faction collection coverage</h3>
      {busy && !coverage && <p>Checking exact identities and proxy evidence…</p>}
      {coverage && <>
        <p><strong>{coverage.exact} / {coverage.selectable} selectable profiles</strong> have an exact owned candidate.</p>
        <p>{coverage.eligible_pool_bodies} distinct bodies from the shared {coverage.physical_collection}-body collection
          can represent at least one profile exactly or with a nonconditional approved proxy.</p>
        <dl>
          <dt>Exact owned</dt><dd>{coverage.exact}</dd>
          <dt>Approved proxy</dt><dd>{coverage.approved_proxy}</dd>
          <dt>Approval or condition required</dt><dd>{coverage.approval_or_condition_required}</dd>
          <dt>Suggested donor only</dt><dd>{coverage.suggestion_only}</dd>
          <dt>No confirmed candidate</dt><dd>{coverage.no_confirmed_candidate}</dd>
        </dl>
        <p>These are profile-level possibilities, not simultaneous purchases. Check the current list for shared-pool
          collisions, required attachments, available quantities and local proxy approvals.</p>
        <button disabled={busy} onClick={inspectCoverage}>Recheck faction coverage</button>
      </>}
    </section>}
    {tab === 'Inventory' && <>
      <div className="advisor-actions">
        <button disabled={busy} onClick={() => void run(async () => {
          await api('/collection/inventory/refresh', 'POST')
          await refresh(); setInventory(await api<InventoryView>('/collection/inventory')); setNotice('Local inventory reloaded.')
        })}>Refresh inventory</button>
        <button disabled={busy} onClick={() => change({action: 'revalidate'})}>Revalidate saved assignments</button>
      </div>
      {inventory && <>
        <p>{inventory.confirmed} distinct confirmed bodies · Source date {inventory.inventory.source_date}</p>
        <p>Historical collection summary · {inventory.reported_baseline} bodies. See collection reconciliation for the source differences.</p>
        <label>Filter inventory<input value={inventoryFilter} onChange={event => {setInventoryFilter(event.target.value);setShown(30)}} /></label>
        {inventoryRows?.slice(0, shown).map(item => <details key={item.id}>
          <summary>{item.name} · {item.quantity ?? 'Unknown quantity'} · {words(item.ownership)}
            {item.ownership === 'owned' && item.quantity !== null && ` · ${item.quantity - (allocated.get(item.id) || 0)} unused`}</summary>
          <p>{item.id} · {item.collections.join(', ')} · {words(item.verification)}
            {item.shared_pool && ' · Shared pool ' + item.shared_pool}</p>
          <p>{item.silhouette === null ? 'Physical dimensions unverified' : `S${item.silhouette} · ${item.base_mm} mm base · ${item.height_mm} mm height`}
            {item.unit_class && ' · ' + item.unit_class}{item.visible_equipment && ' · ' + item.visible_equipment}</p>
          {item.conversion !== 'none' && <p>Conversion · {words(item.conversion)}</p>}
          {!!item.secondary_pool_ids.length && <p>Associated secondary pools · {item.secondary_pool_ids.join(', ')}</p>}
          <p>{item.notes}</p><p>{item.sources.join(' · ')}</p>
        </details>)}
        {inventoryRows && inventoryRows.length > shown && <button onClick={() => setShown(shown + 30)}>Show more models</button>}
      </>}
    </>}
  </div>
}
