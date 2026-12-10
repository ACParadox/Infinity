import {describe, expect, it} from 'vitest'
import {query} from './api'
import {itemNames, signed, teamIds, words} from './display'
import type {Block} from './api'

describe('workspace display', () => {
  it('displays explicit costs and preserves an uncapped Fireteam count label', () => {
    expect(signed('0.5')).toBe('+0.5')
    expect(signed('-1')).toBe('-1')
    expect(words('aro')).toBe('ARO')
    expect(words('chain_of_command')).toBe('Chain of command')
  })
  it('deduplicates display tags and serialized identifiers', () => {
    expect(itemNames([{id: 2, name: 'Doctor', parameters: [], quantity: 1},
      {id: 2, name: 'Doctor', parameters: [], quantity: 1}])).toBe('Doctor')
    expect(teamIds({team_ids: ['a', 'b'], team_id: 'a'} as Block)).toEqual(['a', 'b'])
    expect(query({profile_id: '103/42/1/1/4', group: 2, rating: ''})).toBe('?profile_id=103%2F42%2F1%2F1%2F4&group=2')
  })
})
