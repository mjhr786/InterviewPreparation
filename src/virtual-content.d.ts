declare module 'virtual:content-index' {
  import type { IndexQuestion } from './lib/types';
  export const questions: IndexQuestion[];
}

declare module 'virtual:content-manifest' {
  export const loadSection: Record<string, () => Promise<{ default: Record<string, string> }>>;
}
