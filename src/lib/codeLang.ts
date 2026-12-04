/** Example-fence language for a section. Default is C#; SQL Server uses T-SQL; Angular and React use TypeScript; Docker uses Dockerfile; Git uses Bash. */

export const DEFAULT_CODE_LANG = 'csharp';

export const SECTION_CODE_LANG: Record<string, string> = {
  section5: 'sql',
  section8: 'typescript',
  section15: 'dockerfile',
  section18: 'bash',
  section20: 'typescript',
};

export function codeLangFor(sectionId: string | undefined | null): string {
  if (!sectionId) return DEFAULT_CODE_LANG;
  return SECTION_CODE_LANG[sectionId] ?? DEFAULT_CODE_LANG;
}
