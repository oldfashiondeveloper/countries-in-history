import {
  Search,
  Layers,
  Globe2,
  CircleHelp,
  CalendarDays,
  Plus,
  Minus,
  LocateFixed,
  Maximize,
  Minimize,
  Swords,
  Star,
  UserRound,
  BookOpen,
  Flag,
  ChevronLeft,
  ChevronRight,
  ChevronDown,
  ArrowRight,
  Play,
  Pause,
  SkipBack,
  SkipForward,
  X,
  Check,
  ExternalLink,
  Hand,
  Mouse,
} from 'lucide'
const icons = {
  Search,
  Layers,
  Globe2,
  CircleHelp,
  CalendarDays,
  Plus,
  Minus,
  LocateFixed,
  Maximize,
  Minimize,
  Swords,
  Star,
  UserRound,
  BookOpen,
  Flag,
  ChevronLeft,
  ChevronRight,
  ChevronDown,
  ArrowRight,
  Play,
  Pause,
  SkipBack,
  SkipForward,
  X,
  Check,
  ExternalLink,
  Hand,
  Mouse,
}
export type IconName = keyof typeof icons
export function icon(name: IconName, size = 18) {
  const fill = ['Play', 'Pause', 'SkipBack', 'SkipForward'].includes(name) ? 'currentColor' : 'none'
  return `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="${fill}" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">${icons[
    name
  ]
    .map(
      ([tag, attrs]) =>
        '<' +
        tag +
        ' ' +
        Object.entries(attrs)
          .map(([key, value]) => key + '="' + value + '"')
          .join(' ') +
        '/>',
    )
    .join('')}</svg>`
}
