export type ArmySummary = {id: number; name: string; status: string}
export type Item = {id: number; name: string | null; parameters: number[]; quantity: number}
export type Profile = {
  id: string; unit_id: number; name: string; option_id: number; points: number; swc: string; slots: number
  servant: boolean; fto: boolean; statline: Record<string, number | boolean | number[]>; orders: Record<string, number>
  base_skills: Item[]; option_skills: Item[]; base_equipment: Item[]; option_equipment: Item[]
  base_weapons: Item[]; option_weapons: Item[]; attached: {profile_id: string; quantity: number; kind: string}[]
}
export type Roster = ArmySummary & {
  profiles: Record<string, Profile>; units: Record<number, {id: number; name: string; ava: number | null}>
  teams: Record<string, {id: string; name: string; formations: Record<string, unknown>}>
}
export type Trooper = {id: string; profile_id: string; group: number; locked: boolean; parent_id: string | null; owner_block_id: string}
export type Block = {
  id: string; role: string; group: number; member_ids: string[]; locked: boolean; modified: boolean
  template_id: string | null; variant_id: string | null; original_variant_id: string | null
  team_id: string | null; team_ids: string[]; label: string
}
export type Team = {id: string; family_id: string; formation: string; member_ids: string[]}
export type Draft = {
  army_id: number; name: string; revision: number; snapshot_revision: string; ruleset_id: string | null
  teams: Team[]; troopers: Trooper[]; blocks: Block[]; groups: {id: number}[]
  exposed_lieutenant: string | null; expensive_primary: string | null
}
export type Diagnostic = {code: string; message: string; severity: string; entities: string[]}
export type Group = {id: number; slots: number; flexible_regular: number; irregular: number
  restricted: {kind: string; provider: string; quantity: number; condition: string | null}[]}
export type Analysis = {
  points: number; slots: number; swc_spent: string; swc_bonus: string; swc_limit: string | null
  status: string; groups: Group[]; allowances_used: Record<string, number>; diagnostics: Diagnostic[]
  teams: {id: string; level: number; bonuses: string[]}[]; capability_counts: Record<string, number>
}
export type Advice = {rule_id: string; explanation: string; priority: string | null; existing_providers: string[]}
export type Coverage = {label: string; providers: string[]; status: string}
export type BlockSummary = {
  id: string; name: string; rating: string | null; roles: string[]; points: number; swc: string
  swc_bonus: string; slots: number; regular: number; irregular: number; restricted: string[]; tags: string[]; warnings: string[]
}
export type Overview = {
  points_limit: number; slots_limit: number; points_remaining: number; swc_remaining: string | null
  group_capacities: number[]; allowances: Record<string, number | null>; coverage: Coverage[]
  blocks: BlockSummary[]; advice: Advice[]
}
export type Saved = {id: string; name: string; army_id: number; revision: number; created_at: string; modified_at: string
  snapshot_revision: string; can_undo: boolean; can_redo: boolean}
export type View = {id: string; draft: Draft; analysis: Analysis; saved: Saved; overview: Overview}
export type Form = {choices: Record<string, string>; families: Record<string, string>; levels: Record<string, number>;
  points: number; swc_spent: string; swc_bonus: string; slots: number}
export type Candidate = {block_id: string; title: string; categories: string[]; status: string; rating: string | null
  tactical_priority: number; advice: Advice[]; formations: Form[]; source_blocks: string[]
  availability: {accepted: boolean; points: number | null; net_swc: string | null; reason: string | null}[]
  configuration: {id: string; label: string; rationale: string; tactical_tags: string[]; key_profiles: string[]
    members: {id: string; profile_id: string; label: string; quantity: number; tactical_tags: string[]}[]
    fireteams: {id: string; family_id: string; member_ids: string[]}[]}}
export type ConfigSelection = {expected_revision: number; block_id: string; configuration_id: string; instance_id: string
  group: number; role?: string; formations: Record<string, string>; families: Record<string, string>; opt_in: boolean}
export type Edit = {expected_revision: number} & Record<string, unknown>
export type Action = {kind: string; id: string; group?: number; destination?: string; profile_id?: string; parent_id?: string
  role?: string; label?: string; order?: string[]; family?: string; formation?: string; member_ids?: string[]}
export type Preview = {accepted: boolean; proposed: Draft; analysis: Analysis; blockers: Diagnostic[]; contributions: string[]
  delta: {points: number; swc_spent: string; swc_bonus: string; slots: number; orders: Record<string, number>
    capabilities: Record<string, number>; allowances: Record<string, number>; team_levels: Record<string, number>}}
export type Option = {label: string; edit: Edit; preview: Preview}
export type Proposal = {explanation: string; edit: Edit; preview: Preview; original_profile: string | null
  replacement_profile: string | null; advice: Advice[]}
export type Budget = {suggestions: Proposal[]; coverage: string | null}

function description(detail: unknown): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map(x => x.message || x.msg).filter(Boolean).join(' · ')
  if (detail && typeof detail === 'object') {
    const value = detail as {message?: string; blockers?: Diagnostic[]; missing_profiles?: string[]}
    if (value.blockers?.length) return value.blockers.map(x => x.message).join(' · ')
    if (value.message) return [value.message, value.missing_profiles?.join(', ')].filter(Boolean).join(' ')
  }
  return 'The request could not be completed.'
}

export async function api<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const response = await fetch('/api' + path, {method,
    headers: body === undefined ? undefined : {'Content-Type': 'application/json'},
    body: body === undefined ? undefined : JSON.stringify(body)})
  if (!response.ok) {
    const payload = await response.json().catch(() => ({})) as {detail?: unknown}
    throw new Error(description(payload.detail) || 'The request could not be completed.')
  }
  return (response.status === 204 ? undefined : await response.json()) as T
}

export function query(values: Record<string, string | number | boolean | undefined>): string {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(values)) if (value !== undefined && value !== '') params.set(key, String(value))
  return params.size ? '?' + params.toString() : ''
}
