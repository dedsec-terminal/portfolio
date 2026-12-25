---
title: "What a PE Import Can Prove"
slug: "what-a-pe-import-can-prove"
date: "2026-12-18"
description: "Why a Windows PE import table only establishes link-time dependencies, demonstrated with a benign compiled C utility and verified offline file checks."
category: "forensics"
tags:
  - pe-format
  - windows-forensics
  - static-analysis
  - binary-triage
published: true
---

Opening a Windows executable and reading its import table takes less than a second. Seeing `WriteFile` next to `CreateFileW` feels like catching a suspect holding a match. That gut reaction breaks down during real binary triage because a compiled import entry records what the linker wired into the program, not what the process actually ran on disk.

In plain terms, an import list is an inventory of tools packed in a toolbox before a trip. Finding a wrench in the bag shows the mechanic brought one along, yet it tells nobody whether a single bolt moved during Tuesday's shift. To separate compiled capability from real host change, defenders have to separate static imports, declared dependencies, and observed output artifacts.

## What an import table actually shows

According to the [Microsoft PE Format specification](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format), an import table is located through the Import Table entry in the Optional Header's data directories rather than sitting inside the file headers themselves. That directory entry points to an array of `IMAGE_IMPORT_DESCRIPTOR` structures inside one of the binary's sections. Each imported DLL gets a descriptor referencing two parallel arrays of `IMAGE_THUNK_DATA` entries, where `OriginalFirstThunk` preserves the Import Lookup Table of function names or ordinals and `FirstThunk` points to the Import Address Table that the Windows loader patches with resolved addresses at startup.

That mechanism explains why static imports over-report and under-report behavior at the same time. Static imports include every API referenced across every compiled branch, even code behind an uncalled command-line flag. Conversely, a binary can avoid the main import directory by resolving functions at runtime through [`LoadLibraryW`](https://learn.microsoft.com/en-us/windows/win32/api/libloaderapi/nf-libloaderapi-loadlibraryw) and [`GetProcAddress`](https://learn.microsoft.com/en-us/windows/win32/api/libloaderapi/nf-libloaderapi-getprocaddress), or by using [linker delay-loaded DLLs](https://learn.microsoft.com/en-us/cpp/build/reference/linker-support-for-delay-loaded-dlls) that only load on first call.

```mermaid
%% Separating link-time declarations from observed execution
flowchart LR
  A["PE Data Directory<br/>points to import descriptors"]:::info --> B["Static Imports<br/>all linked branches in binary"]:::warn
  B --> C["Mode Gate<br/>--verify skips write branch"]:::neutral
  C --> D["Observed Artifact<br/>copy.txt absent or created"]:::info
```

## One concrete example in 25 lines of C

Consider a small configuration utility with two flags. Passing `--verify` opens `settings.txt` read-only and exits zero if the contents match `mode=lab`. Passing `--export` runs that same read check and then writes an exact backup to `copy.txt` using `CREATE_NEW` so an existing backup is never overwritten.

Both flags live inside one `main` function, so one binary carries imports for both paths. Below is the complete benign `cfgcheck.c` source used in this walkthrough.

```c
#include <windows.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    int export = strcmp(argv[1], "--export") == 0;
    if (!export && strcmp(argv[1], "--verify") != 0) return 1;

    HANDLE in = CreateFileW(L"settings.txt", GENERIC_READ,
        FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (in == INVALID_HANDLE_VALUE) return 2;
    char data[64];
    DWORD got = 0, sent = 0;
    BOOL ok = ReadFile(in, data, sizeof data, &got, NULL);
    CloseHandle(in);
    if (!ok || got != 8 || memcmp(data, "mode=lab", 8) != 0) return 3;
    if (!export) return 0;

    HANDLE out = CreateFileW(L"copy.txt", GENERIC_WRITE,
        0, NULL, CREATE_NEW, 0, NULL);
    if (out == INVALID_HANDLE_VALUE) return 4;
    ok = WriteFile(out, data, got, &sent, NULL);
    CloseHandle(out);
    return ok && sent == got ? 0 : 5;
}
```

## Verified offline walkthrough

You can reproduce every claim in this article offline in a clean temporary PowerShell folder with MinGW GCC. In my verification run on Windows with MinGW GCC 16.1.0, compiling `cfgcheck.c` with strict warnings produced `cfgcheck.exe` with zero warnings, and dumping its PE import directory confirmed all four file APIs under `KERNEL32.dll`.

```powershell
$lab = Join-Path $env:TEMP ("pe-import-lab-" + [guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory -Path $lab | Out-Null
Push-Location $lab

# Save cfgcheck.c into $lab first, then compile with warnings as errors
gcc.exe -O2 -Wall -Wextra -Werror cfgcheck.c -o cfgcheck.exe
objdump.exe -p cfgcheck.exe | Select-String -Pattern "DLL Name: KERNEL32|CreateFileW|ReadFile|WriteFile|CloseHandle"
```

Running `objdump.exe -p` on `cfgcheck.exe` lists `KERNEL32.dll` alongside `CloseHandle`, `CreateFileW`, `ReadFile`, and `WriteFile`. From static inspection alone, nothing distinguishes a read-only `--verify` run from a file-writing `--export` run on that exact executable.

Next, create an 8-byte ASCII `settings.txt` file containing `mode=lab` with no trailing newline, then execute both modes against the same compiled `cfgcheck.exe`.

```powershell
[System.IO.File]::WriteAllText((Join-Path $lab "settings.txt"), "mode=lab", [System.Text.Encoding]::ASCII)
(Get-Item settings.txt).Length

.\cfgcheck.exe --verify
Write-Output "verify_exit=$LASTEXITCODE copy_exists=$(Test-Path copy.txt)"

.\cfgcheck.exe --export
Write-Output "export1_exit=$LASTEXITCODE copy_len=$((Get-Item copy.txt).Length)"

.\cfgcheck.exe --export
Write-Output "export2_exit=$LASTEXITCODE"

Get-FileHash settings.txt, copy.txt -Algorithm SHA256
Pop-Location
Remove-Item -Recurse -Force $lab
```

Every run matched the branch conditions in `cfgcheck.c`. On `--verify`, the binary exited `0` with `copy.txt` absent (`False`), proving the `WriteFile` import never produced a file artifact on that execution path. On the first `--export`, the exact same executable exited `0` and created an 8-byte `copy.txt` whose SHA-256 hash (`BD7B3361533AE82C7DB5170D0CFA65574CA3DE16922C4A1927D5A43F7CD4DFC1`) matched `settings.txt`. On the repeated `--export`, the binary exited `4` because [`CreateFileW`](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) with `CREATE_NEW` refuses to overwrite an existing file, failing before `WriteFile` could run.

## Separating what each evidence tier proves

Notice what this offline test established and what it did not establish. Comparing `settings.txt` and `copy.txt` on disk proves an artifact state after execution, yet matching file hashes alone never proves that zero intervening writes occurred between checks. Even inside runtime telemetry, opening a handle with `GENERIC_WRITE` grants write access rather than proving bytes were written, and because no [Process Monitor](https://learn.microsoft.com/en-us/sysinternals/downloads/procmon) capture ran during this lab, syscall-level event timelines remain unobserved here.

<table>
<thead>
<tr><th>Evidence layer</th><th>What it establishes</th><th>What it leaves open</th></tr>
</thead>
<tbody>
<tr><td>Static import table</td><td>Link-time DLL and API dependencies</td><td>Whether a branch ran or dynamic loading hid extra APIs</td></tr>
<tr><td>Exit code and disk files</td><td>Final output artifact and hash match</td><td>Intervening syscalls or writes reverted before hashing</td></tr>
<tr><td>Host telemetry capture</td><td>Handle access masks, paths, and write calls</td><td>Uncaptured windows or external processes outside filter</td></tr>
</tbody>
</table>

Treat a PE import table as a triage index rather than a verdict. When an investigation needs to confirm whether a binary merely links `WriteFile` or actually wrote to a target path, use static imports to guide which flags and strings you inspect, then require recorded host telemetry or controlled execution artifacts before writing the final finding.
