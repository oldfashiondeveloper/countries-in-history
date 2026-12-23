import type { Border } from './model'

export type Claim = Border & { source: string; color: string }
export const isClaim = (item: Border): item is Claim => item.id < 0
