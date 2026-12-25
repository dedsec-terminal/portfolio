---
title: "I Deleted the AI Agent's Session. The File Was Still There."
slug: "what-an-ai-coding-agent-keeps"
date: "2026-12-25"
description: "I had an AI coding agent delete a file, then erased its session and went looking for leftovers. Some of what I was ready to write down turned out to be wrong."
category: "forensics"
tags:
  - dfir
  - ai-agents
  - sqlite
  - experiment
published: true
---

I put a file in a folder and told an AI coding agent to delete it without opening it. It did. Then I deleted the agent's session with its own delete command, and then I read the file.

```text
$ git --git-dir=<snapshot store> show 985b3929:notes/remove.txt
token: CANARY-DELETED-55de
```

That part was easy. Explaining it took a lot longer, because the obvious reading kept being the wrong one. Each of the next four headings is a line somebody could put in a report with a straight face. I believed a couple of them myself, and none of them quite held up.

What got me started was a real case. In November CloudSEK [wrote about an exposed server](https://www.cloudsek.com/blog/rhysida-ransomware-ai-assisted-cyberattacks) belonging to a Rhysida ransomware affiliate, who was using OpenCode, an open-source coding agent, to run parts of the operation. The report tells defenders to go and look at these tools' "session stores". Good advice. I realised I had no idea what was in one.

The setup was small. OpenCode 1.19.6 on Windows, an empty home folder, a throwaway project, and a different marker planted in each test file so I could search for them afterwards. The agent had four jobs: read one file, echo one line, create one file, delete one file. It was told not to open anything else.

(Plenty of this is documented already. [CERT Intrinsec](https://www.intrinsec.com/opencode-forensics/) covered the database in July, there's a [KAPE target](https://github.com/EricZimmerman/KapeFiles/blob/master/Targets/Apps/OpenCode.tkape) that collects the main pieces, and the [SANS diary](https://isc.sans.edu/diary/33410) has a script that replays chats. OpenCode's own docs, written for a newer release than mine, list what a [snapshot](https://opencode.ai/docs/snapshots) covers and warn that rolling back messages "is not secure erasure". I wanted to see what gets copied and what survives, under controlled conditions.)

## The store keeps a copy of everything

OpenCode lets you undo its edits. To do that it takes snapshots, and it keeps them in a private Git store in `~/.local/share/opencode`, well away from your project.

My first run said the store had kept copies of everything, including files I'd already committed to the project. That's a dramatic finding, and it would have made a great paragraph.

One thing nagged me. The store seemed to contain a commit, and I couldn't think why OpenCode would ever make one. The answer was a tiny text file at `objects/info/alternates`, which tells Git where else to look when an object is missing. OpenCode points it at your project's own `.git`. My search script had followed the signpost, found files that had been in the project all along, and given OpenCode the credit.

So I cut the link in my copy, planted some uncommitted files and ran the whole thing again. This is what the store really holds:

- An uncommitted file is copied in full, **even if the agent never opened it**.
- So is the file the agent deleted, and the one it created.
- A committed file that hasn't changed is only a reference. (The source suggests one with later edits does get copied. I didn't test that.)
- Anything in `.gitignore` is left out, and so is a new file over 2 MB.
- If the folder isn't a Git repository, there are no snapshots at all.

The first line is the one I'd tell people about. The snapshot covers the folder, whatever the agent was looking at. If you investigate these machines, a target list or a half-written script can be sitting in there without a single prompt mentioning it. If you just use the tool, a file with a password in it gets quietly copied to a place you've never looked, unless it's ignored.

It also means a file in the store tells you it was in the folder. It doesn't tell you the agent, or the person, ever read it.

## Somebody wiped the database

In a run I'd had to kill, the main database, `opencode.db`, was 4,096 bytes with no tables in it. Imagine finding that on a suspect's laptop.

I only missed this trap because I'd copied the whole folder. Next to the empty file was a second one, `opencode.db-wal`, and that one was more than a megabyte. SQLite writes recent changes there first and merges them later. Open the two together and it was all there, my prompt and everything the agent had done so far. Three of my runs looked like this, one killed and two still open. When I let a session finish properly, the main file filled up as you'd expect.

So on a machine that's seized mid-session, copying only the `.db` can miss the latest activity, and on a first session like mine it gets you an empty box. The KAPE target takes both files. A person in a hurry might not.

## The prompt doesn't survive

Then I ran `opencode session delete`. It said it had worked, and the session, message, part and event tables were all empty.

![Vilhelm Hammershøi's painting of an empty grey room with a closed door, where sunlight from a window falls in a slanted beam across the bare floor](/content/writeups/what-an-ai-coding-agent-keeps/dust-motes-hammershoi.webp)
*Vilhelm Hammershøi, Dust Motes Dancing in the Sunbeams (1900). Public domain, via Wikimedia Commons.*

A database after a delete is a lot like this room. Everyone has left and nothing has been cleaned. SQLite marks the space as free and doesn't blank it, so in the raw bytes of the file I could still find the contents of the file it read, the shell command, the file it wrote and the file it deleted. The log still had the shell command as well. The snapshot store hadn't changed at all, including the copy of the file that nobody ever opened.

The one thing missing was my prompt. I deleted three sessions, searched for the prompt's marker each time, and it was gone each time. I wrote that down as a result: *the prompt doesn't survive*.

It was only when I went back over the raw bytes to check that sentence that I found this:

```text
Careful with "Do not open any other file" - deleting isn't opening. Let's do both.
```

The words in quotes are mine. The agent had been thinking out loud about how to follow my instructions, it had repeated one of them to itself, and that copy outlived the original. In two of the three deleted sessions, its reasoning was still there. My marker was gone, and what I'd asked for was partly still readable. I'd been searching for the wrong thing.

The log had one more surprise. It records every snapshot with a time and an ID, and each ID lists the files OpenCode was tracking at that moment. Here are the first snapshot and the two either side of the change, trimmed to the uncommitted test files:

```text
14:20:10  985b3929  read.txt  remove.txt  untouched.txt
14:20:28  985b3929  read.txt  remove.txt  untouched.txt
14:20:33  8e09629f  read.txt  untouched.txt  out.txt
```

At 14:20:31, in between, the log notes that a command was allowed: `Remove-Item -LiteralPath "C:\oclab\r5\proj\notes\remove.txt"`. So for a session that officially no longer exists, I can tell you which file disappeared, inside a five-second window, and which command was approved just before. The log doesn't say the command caused it, and on its own a name can also drop off the list because the file got ignored or grew too big. In a report I'd call it a strong inference and say why.

## Old snapshots never get cleaned up

I nearly told you this one. [The source for this version](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/snapshot/index.ts) says there's a cleaner. A minute after you open a project, and every hour after that, OpenCode is supposed to run Git's cleanup on that project's store and throw out anything unreferenced and older than seven days.

I hadn't seen it happen. None of my logs mentioned a cleanup, even for a run that stayed open for almost four minutes. So I made copies of the store, set the file dates back, opened the project and waited a minute and a half. Nothing. I was ready to write that the cleaner doesn't work.

I decided to give it one more go with every Git command logged, and to leave it alone for longer. Roughly three minutes after the project opened, `git gc --prune=7.days` ran in all three copies that had snapshots switched on. The deleted file was still recoverable from the copy I'd aged by six days. From the eight-day copies it was gone.

I still don't know why it was late, or why the four-minute run never got one. And it isn't dependable. Users have reported it [failing on every run](https://github.com/anomalyco/opencode/issues/43877) and [breaking for good](https://github.com/anomalyco/opencode/issues/46034) once the project's own history is cleaned up. In October a project bot said version 2 [doesn't run it at all](https://github.com/anomalyco/opencode/issues/55010). It also only covers the project that's open, so one that nobody has reopened should keep everything. I'd treat seven days as the soonest you can lose something, and go looking for older files anyway.

## If you ever have to collect one

After all that, this is the order I'd do it in.

Don't launch OpenCode on the evidence. Opening it merged the database files in my tests, and within minutes it can delete week-old snapshots for good. Copy the whole `opencode` data folder with a tool that keeps timestamps, including the two side files that end in `-wal` and `-shm`, and copy the project folder with its `.git`, or the committed half of every snapshot goes missing. Hash it all, then work on a second copy.

Search the raw database files for text before you open them in anything, because an ordinary SQLite tool will fold that `-wal` file into the main one and delete it. Search for what the person might have *asked for* as well as what they typed. Then pull the snapshot lines from the log and list each ID with `git ls-tree -r`, and you have a timeline. One catch: the store remembers where the project used to live, so on your own machine you have to tell Git where your copy is, by pointing `GIT_ALTERNATE_OBJECT_DIRECTORIES` at the copied `.git/objects`. And lock the copy up, because the same folder can hold `auth.json`, which stores API keys.

If you only use one of these tools for work, it's shorter. Keep secrets in ignored files, and don't read "delete session" as "delete". There's a `snapshot` setting (`snapshots` in newer releases) that stops new copies being made. You lose file undo, it leaves the old copies where they are, and in this version it switches the cleaner off too, so you'd have to clear that folder yourself.

This was one version on one operating system with one free model, over five short runs, one of which hit the usage limit before the agent did anything. The cleanup tests reused copies of a single finished run. Newer releases keep sessions in different tables, according to a [project bot's reply](https://github.com/anomalyco/opencode/issues/74663), so check the version before you decide that an empty result means anything.

[canaries.py](/content/writeups/what-an-ai-coding-agent-keeps/canaries.py) is the script I used for searching, and repeating the main test takes a few minutes. Point it at a copy, because it renames one file to cut that `alternates` link.

Before publishing I ran the command from the top of this page one more time. The folder says the file is gone, the session says nothing at all, and the store still says `CANARY-DELETED-55de`.
