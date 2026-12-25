---
title: "Cross-Examining a PE Import Table"
slug: "what-a-pe-import-can-prove"
date: "2026-12-18"
description: "A Windows program imports WriteFile and VirtualProtect. Is it guilty? A courtroom transcript with a real binary, 46 imports and one very honest witness."
category: "forensics"
tags:
  - pe-format
  - windows-forensics
  - static-analysis
  - binary-triage
published: true
---

**CLERK:** The matter of `cfgcheck.exe`, a Windows program of 137,394 bytes, accused of writing a file. Let the record show that the program is real and has been run, which is more than can be said for the court. The prosecution calls the import table.

## For the prosecution

**PROSECUTOR:** Please tell the court what you are.

**WITNESS:** I'm a list. Windows programs come in a file format called PE, and I'm one of the tables inside. When a program is built, a tool called the linker writes down which shared libraries it needs, the ones Windows calls DLLs, and which functions it wants from each. [Windows reads me when the program starts](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format) and fills in the addresses.

**PROSECUTOR:** Is there a function called `WriteFile` on this list?

**WITNESS:** There is.

**PROSECUTOR:** And `CreateFileW`, which opens files and creates them?

**WITNESS:** Yes.

**PROSECUTOR:** And would you read out the entry just above `VirtualQuery`?

**WITNESS:** `VirtualProtect`.

**PROSECUTOR:** Which changes what a program is allowed to do with its own memory. Malware is very fond of it, I understand.

**WITNESS:** I wouldn't know. I'm a list.

**PROSECUTOR:** No further questions.

![Honoré Daumier's drawing of a lawyer in black robes leaning over the bar with a pleading face, one arm flung out towards the calm woman he is defending](/content/writeups/what-a-pe-import-can-prove/counsel-for-the-defense-daumier.webp)
*The defence rises. Honoré Daumier, Counsel for the Defense (about 1862-1865). CC0, National Gallery of Art, via Wikimedia Commons.*

## For the defence

**DEFENCE:** You've told us `WriteFile` is on your list. Did my client write a file?

**WITNESS:** I don't know.

**DEFENCE:** You don't know?

**WITNESS:** I'm finished before the program runs for the first time. I've never seen it do anything.

**DEFENCE:** Then perhaps we should look at what it was built from. I ask that the source be read into the record. All of it, since it's short.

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

**DEFENCE:** It takes one of two flags. With `--verify` it opens a settings file, checks that it says `mode=lab`, and leaves. With `--export` it does the same and then saves a copy. Which flag was used on the day in question?

**WITNESS:** I couldn't say.

**DEFENCE:** Would you look any different, one way or the other?

**WITNESS:** No. It's one program, so there's one of me. Everything either flag might need is on the list.

## The court tries it

**JUDGE:** Can we simply run the thing?

**DEFENCE:** We hoped you'd ask. MinGW GCC 16.1.0, the UCRT64 build from MSYS2, with warnings treated as errors, and a settings file of exactly eight bytes. Another compiler would bring a different crowd with it, so the count may change.

```powershell
# in an empty folder, with cfgcheck.c saved in it
gcc.exe -O2 -Wall -Wextra -Werror cfgcheck.c -o cfgcheck.exe
[System.IO.File]::WriteAllText("$PWD\settings.txt", "mode=lab", [System.Text.Encoding]::ASCII)

.\cfgcheck.exe --verify; "exit $LASTEXITCODE, copy exists: $(Test-Path copy.txt)"
.\cfgcheck.exe --export; "exit $LASTEXITCODE, copy exists: $(Test-Path copy.txt)"
.\cfgcheck.exe --export; "exit $LASTEXITCODE"
Get-FileHash settings.txt, copy.txt -Algorithm SHA256

objdump.exe -p cfgcheck.exe                    # the witness, in full
gcc.exe -O2 -c cfgcheck.c; nm.exe -u cfgcheck.o  # what the source alone asks for
```

**CLERK:** First run, `--verify`. Exit code 0, and there's no `copy.txt`. Second run, `--export`. Exit code 0, and `copy.txt` is there, eight bytes, with the same SHA-256 as the settings file, `BD7B3361…DFC1`. Third run, `--export` again. Exit code 4.

**JUDGE:** Four?

**DEFENCE:** It asked Windows for a brand new file with [`CREATE_NEW`](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew), and there already was one, so it gave up before it reached `WriteFile`. Three runs of the same program, with the same witness attached, and it wrote a file in one of them.

## The defence counts

**DEFENCE:** Back to the witness. How many functions are you holding, in total?

**WITNESS:** Forty-six.

**DEFENCE:** I have here the compiler's output for my client's source alone, before the linker touched it. It asks for five functions by name that a Windows programmer would recognise. `CreateFileW`, `ReadFile`, `WriteFile`, `CloseHandle` and `strcmp`. Where did the other forty-one come from?

**WITNESS:** They came with the building. Every program from that compiler gets some startup code, and the startup code has needs of its own.

**DEFENCE:** `VirtualProtect`?

**WITNESS:** One of those.

**DEFENCE:** The disassembly has it called from two routines, `mark_section_writable` and `_pei386_runtime_relocator`. Does either name appear anywhere in my client's source?

**WITNESS:** I don't believe they do.

*(The prosecutor is seen looking for a piece of paper.)*

**DEFENCE:** One last thing. My client's source also calls `memcmp`, to compare those eight bytes. Would you read me that entry?

**WITNESS:** I haven't got one.

**DEFENCE:** It's right there in the source.

**WITNESS:** Then the compiler must have dealt with it on the spot. Nobody told me.

**DEFENCE:** So you're holding forty-one names my client never wrote, and you're missing one that they did.

**WITNESS:** I've been honest with you the whole way through.

**DEFENCE:** You have. That's what worries me.

## One more from the prosecution

**PROSECUTOR:** Let's turn it round, then. If a program *doesn't* have `WriteFile` on its list, are we safe?

**WITNESS:** No. A program can load a DLL while it's running with [`LoadLibraryW`](https://learn.microsoft.com/en-us/windows/win32/api/libloaderapi/nf-libloaderapi-loadlibraryw) and ask for any function by name with [`GetProcAddress`](https://learn.microsoft.com/en-us/windows/win32/api/libloaderapi/nf-libloaderapi-getprocaddress). There are also [delay-loaded DLLs](https://learn.microsoft.com/en-us/cpp/build/reference/linker-support-for-delay-loaded-dlls), which are written down somewhere else. I'd usually have `LoadLibraryW` and `GetProcAddress` themselves on my list, and that's worth noticing. I wouldn't have the names they were sent to fetch.

**PROSECUTOR:** I see.

**WITNESS:** People do ask me a lot of questions I can't answer.

## The judge sums up

**JUDGE:** Members of the jury, you've heard from a witness who told the truth and wasn't there.

It can tell you what this program was built to be able to reach for. That's useful. It tells an investigator which flags to look at and which strings to search for, and I'd want to see it early in any case. It can't tell you what the program did, and some of what's on the list was put there by the compiler.

You watched it write a file this morning, in one run out of three, and you've heard that the copy matched. That tells you about this morning. Even then we only saw how things stood afterwards, and not what happened in between, or in what order. For that you'd need something that was recording while the program ran, such as [Process Monitor](https://learn.microsoft.com/en-us/sysinternals/downloads/procmon), and nobody in this case had it switched on. And if such a recording only shows the file being opened with permission to write, bear in mind that permission isn't writing either.

You may now retire and consider your verdict.

**FOREMAN:** Your Honour, we don't need to. Could somebody just show us the folder?
