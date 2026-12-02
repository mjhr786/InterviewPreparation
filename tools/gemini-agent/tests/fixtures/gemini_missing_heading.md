## Short answer

.NET Core is the cross-platform, open-source successor to the Windows-only .NET Framework.

## Detailed explanation

The runtime is modular and ships as NuGet packages.

## Example

```csharp
using System;

public class Program
{
    public static void Main()
    {
        Console.WriteLine("hello");
        // hello
    }
}
```

A tiny console check.

## Follow-up questions

### Q: When would you still choose .NET Framework?
You would choose it for existing System.Web apps, WPF/WinForms that are not yet migrated, or libraries that still need full Framework-only APIs. New HTTP services should start on ASP.NET Core.

### Q: What does self-contained deployment mean here?
The published folder includes the runtime so the target machine does not need a shared framework install. The trade-off is a larger artifact and you patch the runtime by republishing.

### Q: How does this show up in an interview architecture discussion?
Interviewers want you to say "cross-platform Kestrel plus a reverse proxy" and to know that the old System.Web pipeline is gone, not just that the name changed.

## Key takeaways

- .NET Core is cross-platform.
- ASP.NET Core uses Kestrel.
- New HTTP APIs should start on ASP.NET Core.
