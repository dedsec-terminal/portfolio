---
title: "What an AI Coding Agent Keeps After You Delete the Session"
slug: "what-an-ai-coding-agent-keeps"
date: "2026-12-25"
description: "I planted marked files in front of OpenCode, had it delete one, erased the session, and went looking. A canary experiment in AI agent forensics."
category: "forensics"
tags:
  - dfir
  - ai-agents
  - sqlite
  - experiment
published: true
---

I put a file in a folder and told an AI coding agent to delete it without opening it. It did. Then I deleted the agent's session with its own delete command.

Here is the file, read back afterwards:

```text
$ git --git-dir=<snapshot store> show 985b3929:notes/remove.txt
token: CANARY-DELETED-55de
```

The question came from a real case. In November CloudSEK [published a look inside a Rhysida affiliate's exposed server](https://www.cloudsek.com/blog/rhysida-ransomware-ai-assisted-cyberattacks) and found the operator using OpenCode, an open-source coding agent, to run parts of the operation. The report tells defenders to review these tools' "session stores". That's good advice, and it left me wondering what is actually in one, and what's left if somebody tries to clean up.

## The setup

I used OpenCode 1.19.6 on Windows with an empty home folder, a nearly empty environment and a throwaway project. Every test file held a unique marker, so afterwards I could search the whole data directory for each one.

The agent got four jobs: read one file, run one `echo`, create one file, delete one file. It was told not to open anything else.

```mermaid
%% One canary run
flowchart LR
  A["Plant markers<br/>one per file and action"]:::info --> B["Run the agent<br/>read, echo, create, delete"]:::neutral
  B --> C["Copy the data folder<br/>search for each marker"]:::info
  C --> D["Delete the session<br/>with OpenCode's own command"]:::warn
  D --> E["Copy and search again<br/>what is left?"]:::danger
```

![Hans Holbein the Younger, The Ambassadors, two men beside shelves of instruments with a stretched skull across the floor](/content/writeups/what-an-ai-coding-agent-keeps/plate-holbein.webp)
*Hans Holbein the Younger, The Ambassadors (1533). Public domain, via Wikimedia Commons. Everything on the shelves is on display. The skull only makes sense if you know where to stand.*

## The basics, which other people found first

OpenCode keeps its data in `~/.local/share/opencode`, and on Windows that's the same path under the user's profile. The main pieces are `opencode.db` (SQLite), a `log` folder and a `snapshot` folder.

This is documented. [CERT Intrinsec](https://www.intrinsec.com/opencode-forensics/) covered the database in July, there's a [KAPE target](https://github.com/EricZimmerman/KapeFiles/blob/master/Targets/Apps/OpenCode.tkape) that collects the database, logs and snapshots, and the [SANS diary](https://isc.sans.edu/diary/33410) has a script that replays chats. OpenCode's own docs, now written for a newer release than the one I tested, list what a [snapshot](https://opencode.ai/docs/snapshots) covers and warn that rolling back messages "is not secure erasure". Start with those. What I wanted to add was a controlled test of what gets captured, and what survives.

## Exhibit A: the store holds files the agent never opened

OpenCode takes snapshots so that you can undo its edits. It does this with a private Git object store, separate from your project's own.

<table>
<thead>
<tr><th>Planted file</th><th>In the snapshot store?</th></tr>
</thead>
<tbody>
<tr><td>Uncommitted, read by the agent</td><td>Yes</td></tr>
<tr><td>Uncommitted, <strong>never opened</strong></td><td><strong>Yes, in full</strong></td></tr>
<tr><td>Uncommitted, deleted by the agent</td><td><strong>Yes, in full</strong></td></tr>
<tr><td>Created by the agent</td><td>Yes</td></tr>
<tr><td>Committed, and unchanged since</td><td>No, only a reference</td></tr>
<tr><td>Listed in <code>.gitignore</code></td><td>No</td></tr>
<tr><td>Uncommitted, over 2 MB</td><td>No</td></tr>
</tbody>
</table>

The snapshot covers the folder and ignores what the agent looked at. For an investigator that's a gift: scratch notes, target lists and half-written scripts can be in there even if no prompt ever mentioned them. For everyone else it's worth knowing that a file holding a password, if it isn't in `.gitignore`, gets copied somewhere you probably don't check.

The [source for this version](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/snapshot/index.ts) agrees with the table, including the 2 MB limit for new files. It also suggests a committed file with later edits gets copied, which I didn't test. And it shows the biggest exception: **no Git repository, no snapshots.** I repeated the run in a plain folder, and the contents of the deleted file and the unopened one didn't turn up anywhere. The deleted file's path was still in the log and the database, because the command named it.

> **Carries:** the file existed in that folder, with that content, when a snapshot was taken.
>
> **Doesn't carry:** that the agent or its user ever read it.

## Exhibit B: the result I nearly got wrong

My first run said something more dramatic. It showed the store keeping copies of *committed* files as well, and I had half a paragraph written about it.

One detail bothered me. The store seemed to contain a commit, and I couldn't see why OpenCode would make one. The answer was a small text file at `objects/info/alternates`, which tells Git to look for missing objects in another repository. OpenCode points it at your project's own `.git`. My search tool had followed the pointer and credited OpenCode with files that had been in the project all along.

I changed the script to cut that link, planted uncommitted files, and ran everything again. The table above is the second run.

The trap works in both directions. Follow the link and you'll overstate what OpenCode copied. Collect the snapshot folder without the project's `.git` and some files will be missing: on my copy the committed file came back as `fatal: bad object`. Take both, and write down which store each object came from.

## Exhibit C: the database that looks empty

In three of my runs, `opencode.db` was exactly 4,096 bytes. Opened alone, it contained **no tables**.

Nothing had been wiped. SQLite was in write-ahead logging mode, so recent changes were sitting in a second file, `opencode.db-wal`, which was between 0.5 and 2 MB. Open the two together and the tables were there, with the prompt and everything the agent had done so far. One of those sessions had been killed and the other two were still open. When I let a session finish normally, everything was merged into the main file.

So on a machine seized mid-operation, grabbing only the `.db` file can miss the newest activity. On a first session like mine, it gets you nothing. The KAPE target takes the companion files. A hurried manual copy might not.

> **Carries:** a tiny database next to a large WAL file means a new data folder whose session is still open or was cut off.
>
> **Doesn't carry:** any sign of tampering.

## Exhibit D: after the delete command

Then I ran `opencode session delete`. It reported success, and the session, message, part and event tables were all empty. This is what was left of a session that had finished normally.

<table>
<thead>
<tr><th>Marker</th><th>Database rows</th><th>Raw bytes of the <code>.db</code></th><th>Log</th><th>Snapshot store</th></tr>
</thead>
<tbody>
<tr><td>My prompt</td><td>gone</td><td>gone, but see below</td><td>no</td><td>no</td></tr>
<tr><td>Contents of the file it read</td><td>gone</td><td><strong>still there</strong></td><td>no</td><td><strong>still there</strong></td></tr>
<tr><td>Shell command</td><td>gone</td><td><strong>still there</strong></td><td><strong>still there</strong></td><td>no</td></tr>
<tr><td>File it created</td><td>gone</td><td><strong>still there</strong></td><td>no</td><td><strong>still there</strong></td></tr>
<tr><td>File it deleted</td><td>gone</td><td><strong>still there</strong></td><td>no</td><td><strong>still there</strong></td></tr>
<tr><td>File it never opened</td><td>never there</td><td>never there</td><td>no</td><td><strong>still there</strong></td></tr>
</tbody>
</table>

SQLite normally marks deleted space as reusable without blanking it, so fragments stay until something overwrites them. I deleted three sessions in total, and my prompt message was gone every time.

Parts of what it said survived anyway. In two of the three, the agent's own reasoning was still sitting in the raw file. This is from the run in the table:

```text
Careful with "Do not open any other file" - deleting isn't opening. Let's do both.
```

The words in quotes are mine. The agent repeated a line of my prompt while deciding how to follow it, and that copy outlived the original.

![Gru's Plan meme: delete the file, delete the session, snapshot store still has the file, snapshot store still has the file](/content/writeups/what-an-ai-coding-agent-keeps/meme-gru.webp)

The log turned out to be the most useful survivor. It records each snapshot with a timestamp and an ID, and each ID lists the files OpenCode was tracking at that moment. Put together, they rebuild a timeline of a session that no longer exists. Trimmed to the uncommitted test files, and to the first snapshot plus the two on either side of the change:

```text
14:20:10  985b3929  read.txt  remove.txt  untouched.txt
14:20:28  985b3929  read.txt  remove.txt  untouched.txt
14:20:33  8e09629f  read.txt  untouched.txt  out.txt
```

Between the last two snapshots, `remove.txt` disappeared and `out.txt` arrived. The log narrows it down further, because OpenCode writes down each permission decision along with the command it applied to. At 14:20:31 it approved this:

```text
Remove-Item -LiteralPath "C:\oclab\r5\proj\notes\remove.txt"
```

> **Carries:** which tracked files existed at each snapshot, roughly when that changed, and which command was approved just before.
>
> **Doesn't carry:** that the command caused the change. That's a strong inference, and the log doesn't state it. It doesn't carry the full prompt either, and even an intact one wouldn't tell you who typed it. And a file missing from the list may only have been ignored or too big.

## Exhibit E: the clock

This evidence expires, and I nearly told you it didn't.

According to the source, OpenCode runs Git's cleanup on the open project's store a minute after launch and then every hour, dropping unreferenced objects older than seven days. None of my test runs had logged one, including a run that stayed open for almost four minutes. So I made copies of the store, changed the file dates and opened the project with OpenCode's own server.

The first attempt ran for about a minute and a half and cleaned nothing, and I was ready to write that the cleanup doesn't work. The second time I recorded every Git command and waited. In all three copies with snapshots switched on, `git gc --prune=7.days` ran roughly three minutes after the project opened.

<table>
<thead>
<tr><th>Age of the snapshot</th><th>After OpenCode's own cleanup</th></tr>
</thead>
<tbody>
<tr><td>6 days</td><td>Deleted file recovered</td></tr>
<tr><td>8 days</td><td>Deleted file <strong>gone</strong></td></tr>
</tbody>
</table>

I don't know why it was late, or why the four-minute run never got one. Don't plan around the exact minute.

The cleanup also isn't guaranteed. It only happens while OpenCode is running, and only for the project it has open, so a project nobody has reopened should keep everything. Users have reported it [failing on every run](https://github.com/anomalyco/opencode/issues/43877), and [failing for good](https://github.com/anomalyco/opencode/issues/46034) after the project's own Git history was cleaned. In October a project bot said version 2 [doesn't run it at all](https://github.com/anomalyco/opencode/issues/55010), and that old snapshot objects were never pruned there.

> **Carries:** seven days is the earliest you should expect to lose a deleted file.
>
> **Doesn't carry:** an expiry date. Look for older material anyway.

## If you have to collect one

1. **Don't launch OpenCode on the evidence.** Opening it folded the WAL into the database in my tests, and within a few minutes it can delete week-old snapshots for good.
2. Copy the whole `opencode` data folder, including the `-wal` and `-shm` files, logs and snapshots, with a tool that keeps timestamps. The dates on the snapshot objects are evidence too.
3. Copy the project folder **with its `.git`**, or you'll lose the committed half of every snapshot. The store links to it by its original absolute path, so on your own machine set `GIT_ALTERNATE_OBJECT_DIRECTORIES` to the copied `.git/objects`.
4. Hash everything, then work on a second copy.
5. Search the raw `.db` **and** `.db-wal` for strings before you query anything. Opening them in an ordinary SQLite tool merges the WAL and deletes it, along with older fragments.
6. Pull the snapshot lines from the log and list each ID with `git ls-tree -r`. That's your timeline.
7. Handle the copy as sensitive. The same folder can hold `auth.json`, which stores API keys.

If you use one of these tools for ordinary work, the lesson is smaller. Keep secrets in ignored files, and don't treat "delete session" as "delete". OpenCode has a `snapshot` setting (`snapshots` in newer releases) that stops new copies, and you lose file undo with it. It doesn't delete what is already stored, and in this version it stops the cleanup of week-old copies too (I left one open for five and a half minutes and nothing was removed), so you'd have to clear the old `snapshot` folder yourself.

## What this doesn't cover

One tool, one version, one operating system, one free model (Big Pickle) and five short runs, one of which hit the free usage limit before the agent did anything. The cleanup tests used copies of one finished run. OpenCode moves quickly. Newer releases store sessions in different tables, according to a [project bot's reply](https://github.com/anomalyco/opencode/issues/74663) to a user who thought nothing had been saved. So queries written for this version can come back empty for a reason that has nothing to do with deletion. Check the version before you conclude anything from a blank result.

## What would change my mind

A run where `session delete` also clears the matching snapshots, or a release that makes it do so. The test takes a few minutes to repeat. [canaries.py](/content/writeups/what-an-ai-coding-agent-keeps/canaries.py) does the searching: point it at a **copy** of the data folder, because it renames one file to cut the link described in Exhibit B.
