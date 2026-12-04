/**
 * Compiles every ```csharp block in the answers (and optionally runs them) so no answer ships broken code.
 *
 *   npm run check-code                  compile all answers
 *   npm run check-code -- 1 2 3         only these question numbers
 *   npm run check-code -- --run         also execute each snippet that has a Main() and print its output
 *
 * Snippets must be complete (declarations + `class Program { static void Main() }`).
 * Tag a block ```csharp no-compile when it intentionally shows invalid code.
 * Each snippet is wrapped in its own namespace so many `class Animal` can coexist.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { codeLangFor } from '../src/lib/codeLang';
import { loadAll, root } from './content';

const args = process.argv.slice(2);
const doRun = args.includes('--run');
const only = new Set(args.filter(a => /^\d+$/.test(a)).map(Number));
const dir = path.join(root, '.codecheck', String(process.pid)); // unique per run so parallel runs don't collide
process.on('exit', () => fs.rmSync(dir, { recursive: true, force: true }));

fs.mkdirSync(dir, { recursive: true });

interface Snip { key: string; ns: string; qNumber: number; code: string; mainClass: boolean }
const snips: Snip[] = [];
for (const q of loadAll()) {
  if (q.aliasOf || (only.size && !only.has(q.number))) continue;
  const sectionId = path.relative(path.join(root, 'content'), q.file).split(path.sep)[0];
  if (codeLangFor(sectionId) !== 'csharp') continue; // SQL uses ```sql; Angular and React use ```typescript; Docker uses ```dockerfile; Git uses ```bash
  const re = /```csharp([^\n]*)\n([\s\S]*?)```/g;
  let m: RegExpExecArray | null, i = 0;
  while ((m = re.exec(q.body))) {
    i++;
    if (/no-compile/.test(m[1])) continue;
    const ns = `Q${q.number}_${i}`;
    snips.push({ key: ns, ns, qNumber: q.number, code: m[2], mainClass: /static\s+(async\s+)?(void|Task|int)\s+Main\s*\(/.test(m[2]) });
  }
}
if (!snips.length) { console.log('no snippets found'); process.exit(0); }

const csproj = `<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Library</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <LangVersion>latest</LangVersion>
    <NoWarn>$(NoWarn);CS0168;CS0219;CS0169;CS0414;CS8618;CS8600;CS8601;CS8602;CS8603;CS8604;CS8625;CS0162;CS0067;CS1998;CS0649;CS0108;CS0114;CS0659;CS0661;CS8632;SYSLIB0011;CS0105;IDE0051</NoWarn>
    <TreatWarningsAsErrors>false</TreatWarningsAsErrors>
  </PropertyGroup>
</Project>
`;
fs.writeFileSync(path.join(dir, 'check.csproj'), csproj);
for (const s of snips) {
  // hoist using directives so they can precede the wrapping namespace
  const lines = s.code.split('\n');
  const usings = lines.filter(l => /^\s*(global\s+)?using\s+[\w.]+\s*;/.test(l) || /^\s*using\s+\w+\s*=/.test(l));
  const rest = lines.filter(l => !usings.includes(l)).join('\n');
  fs.writeFileSync(path.join(dir, `${s.key}.cs`), `${usings.join('\n')}\nnamespace ${s.ns}\n{\n${rest}\n}\n`);
}

console.log(`compiling ${snips.length} snippets...`);
const b = spawnSync('dotnet', ['build', path.join(dir, 'check.csproj'), '-nologo', '-clp:ErrorsOnly', '-v', 'q'], { encoding: 'utf8', shell: false });
const text = (b.stdout || '') + (b.stderr || '');
const errs = [...new Set(text.split('\n').filter(l => /error\s+\w+\d+/.test(l)))];
if (b.status !== 0) {
  for (const e of errs) {
    const f = /([\w]+)\.cs\((\d+),/.exec(e);
    const num = f ? /^Q(\d+)_/.exec(f[1])?.[1] : undefined;
    console.log(`  ${num ? `Q${num} snippet ${f![1]} line ${f![2]}:` : ''} ${e.replace(/^.*?error/, 'error').trim()}`);
  }
  if (!errs.length) console.log(text);
  console.log(`\nFAILED: ${errs.length} error(s)`);
  process.exit(1);
}
console.log('all snippets compile');

if (doRun) {
  const host = path.join(dir, 'host');
  fs.mkdirSync(host, { recursive: true });
  fs.writeFileSync(path.join(host, 'host.csproj'), `<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net10.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><Nullable>disable</Nullable></PropertyGroup></Project>`);
  fs.writeFileSync(path.join(host, 'Program.cs'), `using System.Reflection;
var asm = Assembly.LoadFrom(args[0]);
foreach (var t in asm.GetTypes().OrderBy(t => t.FullName))
{
    var m = t.GetMethod("Main", BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic);
    if (m == null || m.GetParameters().Length > 1) continue;
    if (args.Length > 1 && !t.Namespace.StartsWith(args[1])) continue;
    Console.WriteLine("=== " + t.Namespace);
    try
    {
        var r = m.Invoke(null, m.GetParameters().Length == 0 ? null : new object[] { new string[0] });
        if (r is Task task) task.GetAwaiter().GetResult();
    }
    catch (TargetInvocationException e) { Console.WriteLine("EXCEPTION " + e.InnerException?.GetType().Name + ": " + e.InnerException?.Message); }
}`);
  const dll = path.join(dir, 'bin', 'Debug', 'net10.0', 'check.dll');
  const r = spawnSync('dotnet', ['run', '--project', path.join(host, 'host.csproj'), '-v', 'q', '--', dll], { encoding: 'utf8' });
  console.log(r.stdout + (r.stderr || ''));
}
