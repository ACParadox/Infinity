export type ArmySummary = {id: number; name: string; status: string}
export type Item = {id: number; name: string | null; parameters: number[]; quantity: number}
export type Profile = {
  id: string; unit_id: number; name: string; option_id: number; points: number; swc: string; slots: number
  servant: boolean; cyberplug?: boolean; fto: boolean; statline: Record<string, number | boolean | number[]>; orders: Record<string, number>
  base_skills: Item[]; option_skills: Item[]; base_equipment: Item[]; option_equipment: Item[]
  base_weapons: Item[]; option_weapons: Item[]; attached: {profile_id: string; quantity: number; kind: string}[]
  alternate_profiles?: string[]
}
export type Roster = ArmySummary & {
  profiles: Record<string, Profile>; units: Record<number, {id: number; name: string; ava: number | null}>
  teams: Record<string, {id: string; name: string; formations: Record<string, {minimum: number; maximum: number}>}>
}
export type Trooper = {id: string; profile_id: string; group: number; locked: boolean; parent_id: string | null; owner_block_id: string}
export type Block = {
  id: string; role: string; group: number; member_ids: string[]; locked: boolean; modified: boolean
  template_id: string | null; variant_id: string | null; original_variant_id: string | null
  team_id: string | null; team_ids: string[]; label: string
  personal_source: {path: string; revision: string} | null
}
export type Team = {id: string; family_id: string; formation: string; member_ids: string[]}
export type Draft = {
  army_id: number; name: string; revision: number; snapshot_revision: string; ruleset_id: string | null
  teams: Team[]; troopers: Trooper[]; blocks: Block[]; groups: {id: number}[]
  exposed_lieutenant: string | null; expensive_primary: string | null
  intentional_omissions: string[]; protected_capabilities: string[]
  collection: CollectionPreferences
  mission: string; mission_revision: string | null; game_plan: string; tactical_preferences: Preferences; game_notes: GameNote[]
}
export type Diagnostic = {code: string; message: string; severity: string; entities: string[]}
export type Group = {id: number; slots: number; flexible_regular: number; irregular: number
  restricted: {kind: string; provider: string; quantity: number; condition: string | null; recipients: string[]}[]}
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
export type ArmyCodeExport = {code: string; url: string; warnings: string[]; points: number;
  swc_spent: string; swc_bonus: string; slots: number}
export type View = {id: string; draft: Draft; analysis: Analysis; saved: Saved; overview: Overview; collection: CollectionSummary}
export type Form = {choices: Record<string, string>; families: Record<string, string>; levels: Record<string, number>;
  points: number; swc_spent: string; swc_bonus: string; slots: number}
export type Candidate = {block_id: string; title: string; categories: string[]; status: string; rating: string | null
  personal: boolean; personal_rating: string | null; favorite: boolean; hidden: boolean; personal_note: string
  personal_revision: number | null
  tactical_priority: number; advice: Advice[]; formations: Form[]; source_blocks: string[]
  availability: {accepted: boolean; points: number | null; net_swc: string | null; reason: string | null; tactical: Impact | null
    collection: CollectionSummary | null}[]
  configuration: {id: string; label: string; rationale: string; tactical_tags: string[]; key_profiles: string[]
    members: {id: string; profile_id: string; label: string; quantity: number; tactical_tags: string[]}[]
    fireteams: {id: string; family_id: string; member_ids: string[]}[]}}
export type ConfigSelection = {expected_revision: number; block_id: string; configuration_id: string; instance_id: string
  expected_inventory_revision?: string
  personal_revision?: number
  group: number; role?: string; formations: Record<string, string>; families: Record<string, string>; opt_in: boolean}
export type Edit = {expected_revision: number} & Record<string, unknown>
export type Action = {kind: string; id: string; group?: number; destination?: string; profile_id?: string; parent_id?: string
  role?: string; label?: string; order?: string[]; family?: string; formation?: string; member_ids?: string[]}
export type Preview = {accepted: boolean; proposed: Draft; analysis: Analysis; blockers: Diagnostic[]; contributions: string[]
  collection: CollectionDelta | null
  tactical: Impact | null
  delta: {points: number; swc_spent: string; swc_bonus: string; slots: number; orders: Record<string, number>
    capabilities: Record<string, number>; allowances: Record<string, number>; team_levels: Record<string, number>}}
export type Option = {label: string; edit: Edit; preview: Preview}
export type Proposal = {explanation: string; edit: Edit; preview: Preview; original_profile: string | null
  replacement_profile: string | null; advice: Advice[]}
export type Budget = {suggestions: Proposal[]; coverage: string | null}
export type Resource = {points: number; swc: string; swc_bonus: string; slots: number
  orders: Record<string, number>; allowances: Record<string, number>}
export type CapabilityChange = {id: string; label: string; kind: string; before_providers: string[]; after_providers: string[]
  before_domains: number; after_domains: number; before_usable: number; after_usable: number
  before_groups: number[]; after_groups: number[]; dependencies: string[]
  access_moves: [string, number, number][]}
export type Impact = {score: number; factors: {id: string; points: number; reason: string}[]; capabilities: CapabilityChange[]
  before: Resource; after: Resource; protected_losses: string[]; weaknesses: string[]; rule_effects: string[]
  base_score: number | null; mission_score: number; personal_score: number}
export type AdvisorOption = {title: string; kind: string; edit: Edit | null; preview: Preview | null; fit: Impact | null
  group: number | null; grade: string | null; status: string | null; members: string[]; formations: string[]
  team_bonuses: string[]; competing_teams: string[]; affected_blocks: string[]; affected_troopers: string[]
  evidence: string | null; limitation: string | null; standalone: Resource | null; escort_value: string[]}
export type BudgetLimits = {max_points?: string; max_swc?: string; include_partial?: boolean}
export type RankedBudget = {options: AdvisorOption[]; coverage: string | null; audited_variants: number}
export type Provider = {name: string; profile_id: string; trooper_id: string; group: number; team_id: string | null
  domain: string; subtype: string; availability: string; condition: string | null; activation: string | null
  support_ids: string[]; deployment: string[]; restricted_orders: string[]; source: {path: string}; confidence: string}
export type Assessment = {coverage: {id: string; dimension: string; label: string; status: string; providers: Provider[]
    usable: number; independent_domains: string[]}[]; specialists: string[]; specialist_types: Record<string, string[]>
  attack_routes: string[]; scoring_routes: string[]; groups: Group[]; critical: string[]; advice: string[]
  findings: Record<string, string[]>; assumptions: string[]; command: string[]; unavailable: string[]
  synergies: {id: string; label: string; availability: string; providers: string[]; source: string}[]
  teams: {id: string; name: string; formation: string; level: number; bonuses: string[]; points: number
    available_points: number; disruption: string | null}[]
  concentration: {domain: string; group: number; points: number; available_points: number; roles: string[]}[]}
export type StressReport = {baseline: Assessment; scenario: Assessment; changes: CapabilityChange[]
  orders: Record<string, number>; lost_synergies: string[]}
export type CompareRow = {label: string; left: string; right: string; different: boolean}
export type Preferences = {weights?: Record<string, number>; group_roles?: Record<string, 1 | 2>
  primary_profiles?: string[] | null; secondary_profiles?: string[] | null; command_profiles?: string[] | null
  favored_categories?: string[] | null; favored_configurations?: string[] | null; unwanted_configurations?: string[] | null
  fireteam_size?: number | null; organization?: 'independent' | 'linked' | 'either' | null
  protection?: string[] | null; omissions?: string[] | null; collection_mode?: CollectionMode | null}
export type GameNote = {section: string; text: string; trooper_ids: string[]; block_ids: string[]}
export type UserMark = {army: number; kind: 'unit' | 'profile' | 'block' | 'configuration' | 'formation'; key: string
  favorite: boolean; hidden: boolean; rating: string | null; note: string}
export type PersonalTemplate = {id: string; revision: number; army: number; roster_revision: string; rating: string | null
  configuration: {id: string; label: string; rationale: string; categories: string[]; key_profiles: string[]
    members: {id: string; profile_id: string; quantity: number; label: string}[];
    fireteams: {id: string; family_id: string; formations: string[]; member_ids: string[]}[]}}
export type LibraryState = {version: number; revision: number; marks: Record<string, UserMark>;
  templates: Record<string, PersonalTemplate>; scopes: Record<string, Preferences>; presets: Record<string, Preset>}
export type LibraryView = {library: LibraryState; warnings: Record<string, string>}
export type Preset = {id: string; name: string; weights: Record<string, number>}
export type Mission = {id: string; name: string; revision: string; category: 'introductory' | 'generic'
  verification: string; deployment: string[]; special_rules: string[]; uncertainties: string[]; sources: string[]}
export type MissionIndex = {missions: Mission[]; presets: Preset[]; decks: {id: string; name: string; status: string; source: string}[]
  capabilities: Record<string, string>}
export type Objective = {id: string; name: string; description: string; points: number[]; timing: string
  any_of: string[][]; condition: string; trait: string | null}
export type Runner = {id: string; profile: string; name: string; group: number; domain: string
  traits: string[]; evidence: string[]; dependencies: string[]; flexible_orders: number}
export type ObjectiveCoverage = {objective: Objective; providers: Runner[]; unknown: Runner[]; domains: number; status: string}
export type MissionReport = {mission: Mission | null; warning: string | null; objectives: ObjectiveCoverage[]
  deck: MissionIndex['decks'][number]; classified: ObjectiveCoverage[]; covered: number; redundant: number
  specialist_routes: number; mobile_routes: number; zone_routes: number; scoring_groups: number[]; tactics: string[]}
export type MissionView = {report: MissionReport; stale_references: Record<string, string[]>; preferences: Preferences}
export type MissionComparison = {left: MissionReport; right: MissionReport; rows: CompareRow[]
  left_collection: CollectionSummary; right_collection: CollectionSummary}
export type PlanUpdate = {mission?: string; game_plan?: string; preferences?: Preferences; notes?: GameNote[]}

export type CollectionMode = 'unrestricted' | 'owned-only' | 'approved-proxy'
export type CollectionPreferences = {mode: CollectionMode; inventory_revision: string | null
  local_approvals: string[]; allow_conditional: boolean; assignments: Record<string, {model_id: string; locked: boolean}>}
export type CollectionSummary = {mode: CollectionMode; inventory_revision: string; status: string; required: number
  exact: number; proxies: number; conditional: number; missing: number; conflicts: number; unknown: number; remaining_compatible: number}
export type ModelChoice = {model_id: string; pool_id: string; name: string; tier: 'exact' | 'A' | 'B' | 'C'; approval: string
  mapping_id: string | null; caveat: string; source: string; eligibility_conflict: boolean; assigned_to: string | null}
export type MiniatureBody = {id: string; trooper_id: string; profile_id: string; name: string; kind: string
  group: number; block_id: string | null; silhouette: number}
export type ChecklistItem = {body: MiniatureBody; choice: ModelChoice | null; status: string; reason: string; locked: boolean}
export type CollectionCoverage = {army_id: number; inventory_revision: string; physical_collection: number;
  eligible_pool_bodies: number; selectable: number; exact: number; approved_proxy: number;
  approval_or_condition_required: number; suggestion_only: number; no_confirmed_candidate: number}
export type CollectionReport = {summary: CollectionSummary; items: ChecklistItem[]; unused: Record<string, number>; notices: string[]}
export type CollectionDelta = {summary: CollectionSummary; blocked: boolean; message: string | null; notices: string[]
  changes: {id: string; name: string; before: string | null; after: string | null; state: string; reason: string}[]
  unresolved: ChecklistItem[]}
export type CollectionCommand = {action: 'mode' | 'assign' | 'reset' | 'unlock' | 'approve' | 'revoke' | 'revalidate'
  mode?: CollectionMode; allow_conditional?: boolean; body_id?: string; model_id?: string; mapping_id?: string}
export type InventoryView = {revision: string; confirmed: number; reported_baseline: number
  inventory: {source_date: string; models: {id: string; name: string; quantity: number | null; ownership: string
    conversion: string; collections: string[]; shared_pool: string | null; silhouette: number | null; base_mm: number | null
    height_mm: number | null; unit_class: string | null; visible_equipment: string | null; sources: string[]
    verification: string; secondary_pool_ids: string[]; notes: string}[]}}

function description(detail: unknown): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map(x => x.message || x.msg).filter(Boolean).join(' · ')
  if (detail && typeof detail === 'object') {
    const value = detail as {message?: string; blockers?: Diagnostic[]; missing_profiles?: string[]; collection?: CollectionDelta}
    if (value.blockers?.length) return value.blockers.map(x => x.message).join(' · ')
    if (value.collection?.message) return value.collection.message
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
