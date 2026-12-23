import type { Border, BorderEntry } from './model'

export type Claim = Border & { source: string; parties?: string[]; administrator?: string }
export const isClaim = (item: BorderEntry): item is Claim => item.id < 0
export const isDispute = (item: BorderEntry): item is Claim & { parties: string[] } =>
  isClaim(item) && !!item.parties?.length
