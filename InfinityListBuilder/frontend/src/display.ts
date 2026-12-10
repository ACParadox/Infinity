import type {Block, Candidate, Form, Item, Profile, Roster} from './api'

export const categories = ['command', 'cheerleaders', 'primary_gunfighter', 'secondary_gunfighter', 'aro',
  'midfield_defense', 'specialist', 'recovery', 'airborne', 'assassin', 'hacking', 'network_projection',
  'assault_warband', 'indirect_fire', 'combat_support', 'chain_of_command']

export function words(value: string) {
  return value === 'aro' ? 'ARO' : value.replace(/[_-]/g, ' ').replace(/^./, character => character.toUpperCase())
}

export function itemNames(items: Item[]) {
  return [...new Set(items.map(item => item.name || String(item.id)))].join(', ')
}

export function itemDetails(items: Item[]) {
  return [...new Set(items.map(item => (item.quantity > 1 ? item.quantity + '× ' : '')
    + (item.name || String(item.id)) + (item.parameters.length ? ' [' + item.parameters.join(', ') + ']' : '')))].join(', ')
}

export function searchText(profile: Profile, roster: Roster) {
  return [profile.name, roster.units[profile.unit_id]?.name, profile.id,
    itemNames([...profile.base_weapons, ...profile.option_weapons, ...profile.base_skills, ...profile.option_skills,
      ...profile.base_equipment, ...profile.option_equipment])].join(' ').toLowerCase()
}

export function exactProfile(profile: Profile) {
  const weapons = itemNames([...profile.base_weapons, ...profile.option_weapons])
  return [profile.name, weapons, '#' + profile.option_id].filter(Boolean).join(' · ')
}

export function teamIds(block: Block) {
  return [...new Set([...block.team_ids, ...(block.team_id ? [block.team_id] : [])])]
}

export function formationLabel(candidate: Candidate, form: Form, roster: Roster) {
  const teams = Object.entries(form.choices).map(([id, type]) => {
    const family = form.families[id] || candidate.configuration.fireteams.find(team => team.id === id)?.family_id
    return [words(type), family && roster.teams[family]?.name.replace(/ Fireteams?$/i, ''),
      form.levels[id] ? 'FT' + form.levels[id] : null].filter(Boolean).join(' · ')
  })
  return teams.join(' / ') || (candidate.configuration.members.length === 1 ? 'Solo' : 'Independent package')
}

export function signed(value: number | string) {
  const number = Number(value)
  return number > 0 ? '+' + number : String(number)
}
