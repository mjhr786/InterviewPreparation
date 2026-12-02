Thinking about the request. The user wants a full interview answer. I should cover hosting, Kestrel, and the name change after 3.1. Let me draft the six headings.

## Short answer

.NET Core is the cross-platform, open-source successor to the Windows-only .NET Framework. ASP.NET Core sits on that runtime and is the stack you use for modern HTTP APIs.

## Detailed explanation

The runtime is modular. You ship a self-contained folder or a framework-dependent install. Kestrel is the in-process web server. The word thinking appears in this body on purpose so wait tests can share the fixture idea.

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

## Pitfalls

Do not call it ".NET Core 5". After 3.1 the product is just .NET 5+.

## Follow-up questions

### Q: When would you still choose .NET Framework?
You would choose it for existing System.Web apps, WPF/WinForms that are not yet migrated, or libraries that still need full Framework-only APIs. New HTTP services should start on ASP.NET Core.

### Q: What does self-contained deployment mean here?
The published folder includes the runtime so the target machine does not need a shared framework install. The trade-off is a larger artifact and you patch the runtime by republishing.

### Q: How does this show up in an interview architecture discussion?
Interviewers want you to say "cross-platform Kestrel plus a reverse proxy" and to know that the old System.Web pipeline is gone, not just that the name changed.

## Key takeaways

- .NET Core is cross-platform; the Framework is Windows-only.
- ASP.NET Core uses Kestrel, not System.Web.
- After 3.1 the product name is .NET, not ".NET Core 5".
