import {useState} from 'react'
import type {Action, Block, CollectionReport, Profile, Roster, Team, Trooper, View} from './api'
import type {CatalogPosition} from './Catalog'
import {exactProfile, itemDetails, teamIds, words} from './display'

type Tools = {
  view: View; roster: Roster
  action: (request: Action, title: string) => void
  browse: (position: CatalogPosition) => void
  extend: (team: Team) => void
  variants: (block: Block) => void
  saveTemplate: (block: Block) => void
  budget: (block: Block, member: Trooper, mode: string) => void
  collection: CollectionReport | null
  assign: (body: string) => void
}

function ProfileCard({profile, roster}: {profile: Profile; roster: Roster}) {
  return <dl className="profile-card">
    <div><dt>Exact loadout</dt><dd>{exactProfile(profile)}</dd></div>
    <div><dt>Weapons</dt><dd>{itemDetails([...profile.base_weapons, ...profile.option_weapons]) || '—'}</dd></div>
    <div><dt>Skills</dt><dd>{itemDetails([...profile.base_skills, ...profile.option_skills]) || '—'}</dd></div>
    <div><dt>Equipment</dt><dd>{itemDetails([...profile.base_equipment, ...profile.option_equipment]) || '—'}</dd></div>
    <div><dt>Stats</dt><dd>{Object.entries(profile.statline).filter(([, value]) => typeof value !== 'boolean')
      .map(([key, value]) => key.toUpperCase() + ' ' + (Array.isArray(value) ? value.join('–') : value)).join(' · ')}</dd></div>
    {!!profile.attached.length && <div><dt>Included models</dt><dd>{profile.attached.map(item =>
      item.quantity + '× ' + (roster.profiles[item.profile_id]?.name || item.profile_id) + ' (' + words(item.kind) + ')').join(' · ')}</dd></div>}
    {profile.alternate_profiles?.filter(id => !profile.attached.some(item => item.profile_id === id))
      .map(id => <div key={id}><dt>Alternate profile</dt><dd>{roster.profiles[id]?.name || id} (same model)</dd></div>)}
    <div><dt>Profile ID</dt><dd className="mono">{profile.id}{profile.fto ? ' · FTO' : ''}</dd>
      <dd>Bracketed numbers are pinned Army modifier IDs.</dd></div>
  </dl>
}

function Member({member, block, tools}: {member: Trooper; block: Block; tools: Tools}) {
  const {view, roster, action, budget} = tools
  const profile = roster.profiles[member.profile_id]
  const [mode, setMode] = useState('')
  const [destination, setDestination] = useState('')
  const [replacement, setReplacement] = useState('')
  const group = mode === 'group1' ? 1 : mode === 'group2' ? 2 : member.group
  const destinations = view.draft.blocks.filter(item => item.id !== block.id && !item.locked
      && item.role.toLowerCase() !== 'command' && (mode === 'block' || (item.group === group &&
        item.role.toLowerCase() === block.role.toLowerCase() && !teamIds(item).length)))
  const owner = member.owner_block_id === block.id
  const model = tools.collection?.items.find(item => item.body.trooper_id === member.id && item.body.id.endsWith('~body'))
  return <details className="member">
    <summary><span>{profile?.name || member.profile_id}</span>
      <small>{member.locked ? 'Locked · ' : ''}{!owner ? 'Referenced · ' : ''}{profile ? profile.points + ' pts' : '—'}</small></summary>
    {profile && <ProfileCard profile={profile} roster={roster} />}
    {owner && model && <div className="member-collection">
      <span>Miniature · {model.choice?.name || words(model.status)}{model.locked && ' · Locked'}</span>
      <button onClick={() => tools.assign(model.body.id)}>Assign miniature</button>
    </div>}
    {owner && profile && <div className="member-actions">
      <div className="action-list">
        <button onClick={() => action({kind: 'lock_member', id: member.id}, 'Member lock')}>{member.locked ? 'Unlock' : 'Lock'}</button>
        {!member.locked && !block.locked && <>
          <button onClick={() => action({kind: 'remove_member', id: member.id}, 'Remove ' + profile.name)}>Remove from army</button>
          <button onClick={() => action({kind: 'detach', id: member.id}, 'Detach ' + profile.name)}>Detach</button>
          <button onClick={() => { setMode('block'); setDestination('') }}>Move to block</button>
          {[1, 2].filter(id => id !== member.group).map(id => <button key={id} onClick={() => {
            setMode('group' + id); setDestination('')
          }}>Move to Group {id}</button>)}
          <button onClick={() => { setMode('profile'); setReplacement('') }}>Change profile</button>
          <button onClick={() => budget(block, member, 'spend_points')}>Slight upgrade</button>
          <button onClick={() => budget(block, member, 'free_points')}>Slight downgrade</button>
        </>}
      </div>
      {mode === 'profile' && <div className="inline-controls">
        <label>Replacement profile<select value={replacement} onChange={event => setReplacement(event.target.value)}>
          <option value="">Choose exact loadout</option>{Object.values(roster.profiles).filter(p => p.unit_id === profile.unit_id
            && p.id !== profile.id && (p.slots || p.servant || p.cyberplug)).map(p => <option value={p.id} key={p.id}>{exactProfile(p)}</option>)}
        </select></label>
        <button disabled={!replacement} onClick={() => action({kind: 'profile', id: member.id, profile_id: replacement}, 'Change ' + profile.name)}>Preview profile</button>
      </div>}
      {['block', 'group1', 'group2'].includes(mode) && <div className="inline-controls">
        <label>Destination block<select value={destination} onChange={event => setDestination(event.target.value)}>
          <option value="">{mode === 'block' ? 'Choose block' : destinations.length ? 'Choose same-category block' : 'Create same-category block'}</option>
          {destinations.map(item => <option key={item.id} value={item.id}>
            {view.overview.blocks.find(entry => entry.id === item.id)?.name || words(item.role)} · Group {item.group}
          </option>)}
        </select></label>
        <button disabled={!destination && (mode === 'block' || destinations.length > 1)} onClick={() => action({
          kind: 'transfer', id: member.id, destination: destination || undefined,
          group: destinations.find(item => item.id === destination)?.group ?? group,
        }, 'Move ' + profile.name)}>Preview transfer</button>
      </div>}
    </div>}
  </details>
}

function TeamControl({team, tools}: {team: Team; tools: Tools}) {
  const {view, roster, extend, action} = tools
  const [choice, setChoice] = useState('')
  const summary = view.analysis.teams.find(item => item.id === team.id)
  const family = roster.teams[team.family_id]
  return <div className="team-row">
    <div><span className="badge blue">{words(team.formation)} · FT{summary?.level ?? '?'}</span>
      <span>{family?.name.replace(/ Fireteams?$/i, '') || team.family_id}</span></div>
    <p>{summary?.bonuses.join(' · ')}</p>
    <details><summary>Fireteam options</summary>
      <div className="inline-controls">
        <label>Formation<select aria-label="Formation" value={choice} onChange={event => setChoice(event.target.value)}>
          <option value="">Choose family and type</option>
          {Object.values(roster.teams).flatMap(item => Object.keys(item.formations).map(type =>
            <option key={item.id + type} value={item.id + '/' + type}>{item.name} · {words(type)}</option>))}
        </select></label>
        <button disabled={!choice} onClick={() => {
          const [family, formation] = choice.split('/')
          action({kind: 'formation', id: team.id, family, formation}, 'Change formation')
        }}>Preview formation</button>
      </div>
      {team.formation === 'core' && team.member_ids.length < (family?.formations.core?.maximum ?? 0) && <button onClick={() => extend(team)}>Suggest next Core member</button>}
    </details>
  </div>
}

function BlockCard({block, tools}: {block: Block; tools: Tools}) {
  const {view, action, browse, variants} = tools
  const stats = view.overview.blocks.find(item => item.id === block.id)
  const [collapsed, setCollapsed] = useState(false)
  const [label, setLabel] = useState('')
  const [manualTeam, setManualTeam] = useState<string[]>([])
  const [form, setForm] = useState('')
  const teams = view.draft.teams.filter(team => teamIds(block).includes(team.id) || (
    !view.draft.blocks.some(item => teamIds(item).includes(team.id))
    && view.draft.troopers.find(item => item.id === team.member_ids[0])?.owner_block_id === block.id))
  const members = block.member_ids.map(id => view.draft.troopers.find(item => item.id === id))
    .filter((item): item is Trooper => Boolean(item))
  const name = stats?.name || block.label || words(block.role)
  const empty = members.length === 0
  function reorder(offset: number) {
    const position = view.draft.blocks.findIndex(item => item.id === block.id)
    const same = view.draft.blocks.slice().map((item, index) => [item, index] as const)
      .filter(([item]) => item.group === block.group)
    const peer = same[same.findIndex(([item]) => item.id === block.id) + offset]?.[1]
    if (peer === undefined) return
    const order = view.draft.blocks.map(item => item.id)
    ;[order[position], order[peer]] = [order[peer], order[position]]
    action({kind: 'reorder', id: block.id, order}, 'Reorder ' + name)
  }
  return <article className={'block-card' + (empty ? ' empty-block' : '')} data-block={block.template_id || block.id}>
    <div className="block-heading">
      <button className="block-title" onClick={() => setCollapsed(!collapsed)} aria-expanded={!collapsed}>
        <span aria-hidden="true">{collapsed ? '▸' : '▾'}</span>
        <div><h3>{name}</h3><small>{(stats?.roles || [block.role]).map(words).join(' · ')}
          {block.modified ? ' · Modified' : ''}{block.locked ? ' · Locked' : ''}</small></div>
      </button>
      {stats?.rating && <span className="badge">{stats.rating}</span>}
      {!empty && stats && <div className="block-cost"><strong>{stats.points}</strong> pts <b>{stats.swc}</b> SWC</div>}
    </div>
    {!collapsed && <div className="block-content">
      {empty ? <button className="subtle" onClick={() => browse({category: block.role.toLowerCase(),
        group: block.group, block: block.id})}>Find {name.toLowerCase()} configurations →</button> : <>
        {stats && <p className="block-meta">{stats.slots} slots · {stats.regular} Regular · {stats.irregular} Irregular
          {stats.restricted.length ? ' · ' + stats.restricted.join(' · ') : ''}</p>}
        {teams.map(team => <TeamControl key={team.id} team={team} tools={tools} />)}
        {members.map(member => <Member member={member} block={block} tools={tools} key={member.id} />)}
        {!!stats?.tags.length && <details className="block-tags"><summary>Capability tags</summary>
          <p>{stats.tags.join(' · ')}</p></details>}
        {stats?.warnings.map(message => <p className="inline-error" key={message}>{message}</p>)}
      </>}
      <details className="block-menu"><summary>Block actions</summary>
        <div className="action-list">
          {block.template_id && <button onClick={() => variants(block)}>Edit curated variants</button>}
        {!empty && <button onClick={() => tools.saveTemplate(block)}>Save as personal block</button>}
          <button onClick={() => browse({category: categoriesFor(block.role), group: block.group, block: block.id})}>Browse additions</button>
          <button onClick={() => action({kind: 'lock_block', id: block.id}, 'Block lock')}>{block.locked ? 'Unlock block' : 'Lock block'}</button>
          <button onClick={() => reorder(-1)}>Move up</button><button onClick={() => reorder(1)}>Move down</button>
          {block.role.toLowerCase() !== 'command' && <button onClick={() => action({kind: 'duplicate', id: block.id,
            destination: crypto.randomUUID(), group: block.group}, 'Duplicate ' + name)}>Duplicate block</button>}
          <button onClick={() => action({kind: 'move_block', id: block.id, group: block.group === 1 ? 2 : 1},
            'Move ' + name)}>Move whole block</button>
          <button onClick={() => action({kind: 'remove_block', id: block.id}, 'Remove ' + name)}>Remove block</button>
        </div>
        <div className="inline-controls"><label>Block name<input value={label} onChange={event => setLabel(event.target.value)} /></label>
          <button onClick={() => action({kind: 'label', id: block.id, label}, 'Rename block')}>Preview name</button></div>
        {!teams.length && members.length >= 2 && <details><summary>Assemble a manual Fireteam</summary>
          {members.map(item => <label key={item.id} className="check"><input type="checkbox"
            checked={manualTeam.includes(item.id)} onChange={event => setManualTeam(event.target.checked ?
              [...manualTeam, item.id] : manualTeam.filter(id => id !== item.id))} />
            {tools.roster.profiles[item.profile_id]?.name}</label>)}
          <div className="inline-controls"><label>Family and type<select value={form} onChange={event => setForm(event.target.value)}>
            <option value="">Choose formation</option>{Object.values(tools.roster.teams).flatMap(item =>
              Object.keys(item.formations).map(type => <option key={item.id + type} value={item.id + '/' + type}>
                {item.name} · {words(type)}</option>))}
          </select></label><button disabled={!form || manualTeam.length < 2} onClick={() => {
            const [family, formation] = form.split('/')
            action({kind: 'create_team', id: block.id, destination: crypto.randomUUID(), family, formation, member_ids: manualTeam},
              'Assemble Fireteam')
          }}>Preview team</button></div>
        </details>}
      </details>
    </div>}
  </article>
}

const categoriesFor = (role: string) => role === 'independent' ? '' : role.toLowerCase()

export function Workspace(tools: Tools) {
  const {view, browse, action} = tools
  return <section className="workspace" aria-label="Army workspace">
    <div className="workspace-header"><div><span className="eyebrow">Order of battle</span><h2>Army workspace</h2></div>
      <button className="primary" onClick={() => browse({category: '', group: 1})}>+ Add block</button></div>
    {view.draft.groups.map(group => {
      const details = view.analysis.groups.find(candidate => candidate.id === group.id)
      const blocks = view.draft.blocks.filter(block => block.group === group.id)
      return <section key={group.id} className="group" aria-label={'Combat Group ' + group.id}>
        <header className="group-header"><div><h3>Combat Group {group.id}</h3>
          <p>{details?.flexible_regular ?? 0} Regular · {details?.irregular ?? 0} Irregular
            {!!details?.restricted.length && ' · ' + details.restricted.filter(order => order.kind !== 'irregular')
              .map(order => order.quantity + ' ' + words(order.kind)).join(' · ')}</p></div>
          <span className="capacity">{details?.slots ?? 0} / {view.overview.group_capacities[group.id - 1] ?? '—'}</span></header>
        <div className="group-blocks">
          {blocks.map(block => <BlockCard key={block.id} block={block} tools={tools} />)}
          {!blocks.length && <p className="empty">No blocks assigned.</p>}
          <div className="group-actions"><button className="subtle" onClick={() => browse({category: '', group: group.id})}>+ Browse blocks</button>
            {!blocks.some(block => block.role.toLowerCase() === 'cheerleaders') && <button className="subtle"
              onClick={() => action({kind: 'placeholder', id: crypto.randomUUID(), group: group.id, role: 'cheerleaders'},
                'Add Group ' + group.id + ' Cheerleaders')}>+ Cheerleaders slot</button>}</div>
        </div>
      </section>
    })}
  </section>
}
