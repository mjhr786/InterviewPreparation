declare module 'virtual:content-manifest' {
  export const loadSection: Record<string, () => Promise<{ default: Record<string, string> }>>;
}
