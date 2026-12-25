---
title: "One File in Eight Comes Back Perfect"
slug: "one-file-in-eight-comes-back-perfect"
date: "2026-12-25"
description: "A ransomware design that destroys 99.6% of a large file can still pass a free decryption test. I modelled it against the sizes of 19,693 real files to see how."
category: "forensics"
tags:
  - ransomware
  - incident-response
  - file-formats
  - experiment
published: true
---

Before a ransom gets paid, somebody usually asks for proof. You send the attackers one or two encrypted files, they send back working copies, and everyone in the room breathes out. The key is real. The tool works. Now it's only about the price.

I built a small model of an encryptor where that test passes and the data is still gone.

The design comes from CloudSEK's [report on the WhiteArmor panel](https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations), published on 17 December 2026. Two caveats before anything else. WhiteArmor [says this encryptor was never used on anyone](https://databreaches.net/2026/12/23/cloudsek-allegedly-hit-by-cyberattack-whitearmor-hackers-claim-data-theft/), and I haven't seen a public case that proves otherwise. The group also says the build is "riddled with bugs". I also don't have a sample. Everything below tests the *published description*, and none of my code encrypts anything. The scripts only write and remove their own test and output files.

## Exhibit A: a normal shortcut with one change

Encrypting terabytes is slow, so many ransomware families only encrypt parts of each file. The skipped parts stay where they were, in plaintext, which is why tools like CyberArk's [White Phoenix](https://web.archive.org/web/20231207073545id_/https://www.cyberark.com/resources/threat-research-blog/white-phoenix-beating-intermittent-encryption) can sometimes salvage content without a key.

CloudSEK describes the same shortcut with one difference. In partial mode the encryptor picks the first 8 KiB of a file, then one 4 KiB block in every megabyte after that. It writes **only those pieces** into a new `.wa` file. Then it overwrites the whole original with random data and deletes it.

```mermaid
%% Where the other 99.6 percent goes
flowchart LR
  A["Original file<br/>say, 1 GiB"]:::info --> B["Pick fragments<br/>8 KiB, then 4 KiB per MiB"]:::neutral
  B --> C["Encrypt fragments<br/>into a new .wa file"]:::warn
  C --> D["Overwrite and delete<br/>the entire original"]:::danger
  D --> E["Decrypt after paying<br/>about 4 MiB comes back"]:::danger
```

The skipped bytes aren't locked. They aren't in the encrypted file at all, and the original has been overwritten. There's nothing for a key to unlock.

![The Raft of the Medusa darkened to near black, with eighteen small highlighted tiles scattered across it](/content/writeups/one-file-in-eight-comes-back-perfect/figure-survival.webp)
*Théodore Géricault, The Raft of the Medusa (1818-1819), public domain, via Wikimedia Commons. My copy is a 16.9 MB JPEG, which is 4,136 blocks of 4 KiB. I drew the painting as its own block map. The 18 framed tiles are what partial mode keeps.*

The arithmetic is short enough to check by eye.

```python
KIB, MIB = 1024, 1024 * 1024

def kept(size, mode):
    if mode == "header":
        return [(0, min(size, 4 * KIB))]
    out = [(0, min(size, 8 * KIB))]
    pos = MIB
    while pos < size:
        out.append((pos, min(size, pos + 4 * KIB)))
        pos += MIB
    return out
```

<table>
<thead>
<tr><th>Original size</th><th>Partial mode keeps</th><th>Header-only mode keeps</th></tr>
</thead>
<tbody>
<tr><td>4 KiB</td><td>100%</td><td>100%</td></tr>
<tr><td>8 KiB</td><td><strong>100%</strong></td><td>50%</td></tr>
<tr><td>64 KiB</td><td>12.5%</td><td>6.25%</td></tr>
<tr><td>1 MiB</td><td>0.78%</td><td>0.39%</td></tr>
<tr><td>10 MiB</td><td>0.43%</td><td>0.04%</td></tr>
<tr><td>1 GiB</td><td>0.39%</td><td>0.0004%</td></tr>
</tbody>
</table>

Look at the second row. A file of 8 KiB or less fits entirely inside the part that gets saved. It decrypts to a perfect copy, matching hash and all.

> **Carries:** under this design, small files survive and large files don't, with a valid key in both cases.
>
> **Doesn't carry:** proof that the real decryptor behaves this way. The report also doesn't say exactly where in each megabyte the block sits, and for small files that matters. I put it at each 1 MiB mark. If the first block came straight after the 8 KiB head, files up to 12 KiB would survive whole. For large files the difference disappears.

## Exhibit B: how many files are that small?

If the answer is "hardly any", this is trivia. So I measured. [GovDocs1](https://digitalcorpora.org/corpora/file-corpora/files/) is a public research corpus of nearly a million files collected from US government websites. I took 20 of its 1,000 archives, evenly spaced, and read only the file listings, which cost about 5 MB of traffic and gave me 19,693 real file sizes.

<table>
<thead>
<tr><th></th><th>Partial mode</th><th>Header-only mode</th></tr>
</thead>
<tbody>
<tr><td>Files that come back whole</td><td><strong>12.5%</strong></td><td>7.2%</td></tr>
<tr><td>Share of all data those files hold</td><td><strong>0.09%</strong></td><td>0.03%</td></tr>
<tr><td>Share of all data that survives anywhere</td><td>1.8%</td><td>0.8%</td></tr>
</tbody>
</table>

About one file in eight comes back perfect. Together they hold less than a thousandth of the data. Under the other block placement I mentioned, it would be 17.8% of files, closer to one in six, holding 0.2% of the data.

The type of file matters more than I expected. Web pages were the biggest group of survivors, at 37% of them. Around 34% of the text files and 35% of the CSVs were small enough to survive, along with half of the PNGs. Take only the PDFs and Office-style documents and it drops to 0.9%.

Now think about which file a stressed person picks for the test. Something small so it uploads quickly. Something harmless so it doesn't leak anything. A little text file, an icon, a config export. The sensible choice for privacy is the worst choice for evidence.

> **Carries:** in a mixed pile of files, ones that would pass a false test are common. They're mostly web pages, plain text and small images.
>
> **Doesn't carry:** your file server. This corpus is old, public and heavy on web pages. Count your own.

## Exhibit C: what the larger files look like

Next I built seven ordinary files, roughly 2 to 12 MB each, kept only the fragments, and gave the result to real parsers: SQLite, Python's zip, gzip and CSV readers, python-docx, Pillow and pypdf.

<table>
<thead>
<tr><th>File</th><th>Kept</th><th>Opens in a standard parser?</th></tr>
</thead>
<tbody>
<tr><td>SQLite database</td><td>0.44%</td><td>No</td></tr>
<tr><td>ZIP archive</td><td>0.73%</td><td>No</td></tr>
<tr><td>gzip</td><td>0.64%</td><td>No</td></tr>
<tr><td>DOCX</td><td>0.53%</td><td>No</td></tr>
<tr><td>JPEG</td><td>0.54%</td><td>No</td></tr>
<tr><td>PDF</td><td>0.46%</td><td>No</td></tr>
<tr><td>CSV</td><td>0.45%</td><td><strong>Yes</strong></td></tr>
</tbody>
</table>

I ran each one twice: once with the fragments joined end to end, which is how I read the report's description of the group's decryptor, and once with every fragment put back at its original position. The report doesn't describe the second, but the positions are fixed, so a better tool could try it. The parsers rejected the first six both times.

Forgiving tools do slightly better. Given the joined fragments, an image decoder that tolerates damage shows a strip 16 pixels high along the top, with real picture in only the first 40% of it, and flat grey below. Unpacking the gzip until it breaks gives the first 712 rows of 180,000. The SQLite file still had 550 of its 150,000 records intact in the surviving pages, so a specialist could carve something out. That's 0.37%.

## Exhibit D: rows that never existed

I expected the CSV to be the good news. Text has no structure to break, so 801 of 180,000 rows loaded cleanly.

Then I compared them with the original and found that **four of the 801 had never been in it.**

The cause is simple once you see it. When fragments are joined, the end of one meets the start of another. If both cuts fall in the middle of a row, the front half of one record fuses with the back half of a different one. Sometimes the result is a perfectly valid row, with one customer's ID and another customer's details.

I repeated it with 40 generated files. Every one contained at least two false rows, and the median was five. In total 195 of 32,326 clean-looking rows, or 0.6%, were fiction.

A missing database is a disaster you notice. A recovered one that is slightly wrong gets loaded back into production.

> **Carries:** "it opened" and "it's correct" are separate tests, and only a comparison with known data covers the second.
>
> **Doesn't carry:** the exact rate for your data. That depends on row length and format. Mine were synthetic.

## Exhibit E: check before you talk to the attackers

Here is the useful part, and it needs no key and no contact with the attackers. If the published layout is right, there are two ways to tell which mode you were hit with.

**The marker.** CloudSEK's disassembly shows partial and header-only files starting with a different tag from full ones: the text `WHARMOR2`, in a 20-byte header. Open a large `.wa` file in a hex viewer and look at the first bytes.

**The size.** The encrypted file is only as big as what was kept.

<table>
<thead>
<tr><th>Original</th><th><code>.wa</code> in full mode</th><th><code>.wa</code> in partial mode</th><th><code>.wa</code> in header-only mode</th></tr>
</thead>
<tbody>
<tr><td>10 MiB</td><td>about 10 MiB</td><td>about 44 KiB</td><td>about 4 KiB</td></tr>
<tr><td>1 GiB</td><td>about 1 GiB</td><td>about 4 MiB</td><td>about 4 KiB</td></tr>
<tr><td>40 GiB</td><td>about 40 GiB</td><td>about 160 MiB</td><td>about 4 KiB</td></tr>
</tbody>
</table>

Take your largest encrypted files and compare them with the original sizes from a backup catalogue, a storage report or an old directory listing. If a 40 GiB virtual disk is now a 160 MiB file and the original is no longer beside it, the rest isn't being held hostage. No key will bring it back. Your chances are backups and any snapshots the payload missed, which CloudSEK calls the main recovery path. Look there before anyone talks about paying.

The size check is my own inference from the report, and I haven't tested either one on a real infection, so treat them as strong leads. Keep the machines isolated while you look, and work from a copy or a read-only mount, because the report says the payload sets itself to run again at logon or after a boot. Check every affected machine, too. The report says affiliates can rebuild the payload in the middle of an intrusion, so two servers may have been hit in different modes.

If a test decryption does happen, make it count:

1. Test at least one file **well over 1 MiB**, plus one of your largest. Under this design a few megabytes would already show the damage, but at least one other family, Obscura, had a bug that only ruined files above 1 GB.
2. Use files you hold a clean copy of, so you can compare hashes. Opening it isn't enough.
3. Test one file per machine and per file type that matters, starting with whatever the business can't run without.
4. You choose the files. They don't.

## Who got here first

The general warning isn't mine. Coveware wrote in November 2025 that proof-of-life tests "almost never include large files", after finding a bug in [Obscura](https://www.veeam.com/blog/obscura-ransomware-data-loss-validation.html) that ruined files over 1 GB. In April 2026 Check Point showed that [VECT 2.0](https://research.checkpoint.com/2026/vect-ransomware-by-design-wiper-by-accident/) throws away information needed to decrypt three of the four chunks it encrypts in any file above 128 KB, while its ransom note offered a sample decryption of "up to 4 small files".

CloudSEK had also already said that paying WhiteArmor doesn't bring back what partial mode destroys. What I've added is how that can slip past a test decryption, because files up to around 8 KiB come back whole, along with the corpus measurement, the false rows and the size check.

## What would change my mind

A sample. If someone encrypts a 6 KiB file and a 6 MiB file with a **partial-mode** build, runs the matching decryptor, and both return with matching hashes, the published description is wrong or incomplete, and so is this post. A full-mode build should return both, so that result alone would prove nothing.

## Run it yourself

The scripts are [survive.py](/content/writeups/one-file-in-eight-comes-back-perfect/survive.py) for the model, [corpus_sizes.py](/content/writeups/one-file-in-eight-comes-back-perfect/corpus_sizes.py) for the census, [formats.py](/content/writeups/one-file-in-eight-comes-back-perfect/formats.py) for the parser tests and [stitched.py](/content/writeups/one-file-in-eight-comes-back-perfect/stitched.py) for the false rows. They work on synthetic data and public file listings.
