---
title: "One File in Eight Comes Back Perfect"
slug: "one-file-in-eight-comes-back-perfect"
date: "2026-12-25"
description: "You pay the ransom because the test file came back identical, and then a 40 GB disk comes back as 160 MB. The company is invented and the arithmetic is real."
category: "forensics"
tags:
  - ransomware
  - incident-response
  - file-formats
  - experiment
published: true
---

*The company in this story is invented, and so is everything that happens to it, down to what the decryptor shows on screen. The arithmetic and the measurements are real. The design is the one CloudSEK [described this month](https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations) in WhiteArmor's encryptor, which the gang calls "riddled with bugs" and [says has never been used on anyone](https://databreaches.net/2026/12/23/cloudsek-allegedly-hit-by-cyberattack-whitearmor-hackers-claim-data-theft/). I know of no public case that proves otherwise, and I've never had a sample.*

It's late, and you've been in this meeting room since the morning.

Every file on the server ends in `.wa`. The backups are older than anybody wants to say out loud. On the big screen there's a chat window with the people who did this, and they're being very professional about it. Send us a file or two, they write. We'll decrypt it for free, so you can see that we keep our word.

Everyone looks at you.

## "Send them something small"

It's a reasonable thing to say, and you may be the one who says it. Something small, because it has to upload. Something boring, because you're about to hand it to criminals. Not the customer database, obviously. You find a little config export, 6 KB of settings nobody would miss.

Ten minutes later it comes back. Somebody finds a clean copy on a laptop and compares the hashes, because you're being careful tonight.

They match.

You can feel the room change. The key is real, the tool works, and from here on it's only about the price.

## "It's working"

So let's say you pay. The decryptor arrives and you point it at the server.

It's fast. Web pages come back, icons, text files, a folder of small exports. Somebody opens a few and they're perfect. The counter climbs into the thousands, and people start talking about who's driving home.

Then it reaches the virtual disk that holds the accounting system. It was 40 GB on Friday. The tool takes its time, reports no error, and moves on to the next file.

The restored disk is 160 MB.

You run it again, and it's still 160 MB. Somebody says the word "corrupted" and somebody else asks the chat window, and the chat window, honestly enough, says that the file has been fully decrypted.

That's true. Everything that was encrypted has been given back.

## "So where's the rest of it?"

Encrypting terabytes is slow, so plenty of ransomware only encrypts pieces of each file. Normally the untouched parts stay on the disk where they were, which is why tools like [White Phoenix](https://web.archive.org/web/20231207073545id_/https://www.cyberark.com/resources/threat-research-blog/white-phoenix-beating-intermittent-encryption) can sometimes salvage something without a key.

This design takes the same shortcut and changes the ending. It has three settings: lock the whole file, keep only pieces of it (partial mode), or keep only the first 4 KiB (header-only mode). In partial mode the pieces are the first 8 KiB, then one 4 KiB block from every megabyte after that. It writes those pieces, and only those, into a new `.wa` file. Then it fills the whole original with random data and deletes it.

![The Raft of the Medusa darkened to near black, with eighteen small highlighted tiles scattered across it](/content/writeups/one-file-in-eight-comes-back-perfect/figure-survival.webp)
*Théodore Géricault's The Raft of the Medusa (1818-1819), public domain, via Wikimedia Commons, as its own block map. My copy is a 16.9 MB JPEG. The 18 framed tiles are everything partial mode would keep.*

Here's the whole rule. If you don't read Python, skip it, because it only repeats the paragraph above:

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

Put your 40 GB disk through it and about 160 MB survives. The other 99.6% was never locked. It was gone before anyone opened the chat window, so there's nothing for a key to open.

Now put your 6 KB config file through it. It fits inside the first 8 KiB. Every byte is kept, encrypted, decrypted and handed back, hash and all. The test passed because of the file you chose.

I wanted to know how unlucky that choice was, so I took the sizes of 19,693 real files from [GovDocs1](https://digitalcorpora.org/corpora/file-corpora/files/), a public collection gathered from US government sites, and ran them all through the rule. **12.5% come back whole.** That's one in eight, and together they hold 0.09% of the data. Around a third of the text files and CSVs would survive, and half of the PNGs. Of the PDFs and Office-type documents, 0.9%. It's an old public collection with a lot of web pages in it, so your file server will give you a different number. Count your own.

Read that list again as a list of things you'd happily send to a criminal. The files that are safest to share are the ones most likely to lie to you.

One caution about my own model: CloudSEK's report doesn't say exactly where in each megabyte the block sits, and I put it on the 1 MiB mark. If it came straight after the first 8 KiB, files up to 12 KiB would survive and the share would be 17.8%, which is worse.

## "Wait, the customer list opens!"

It's the first good news in an hour. The disk won't mount, the document archive won't open, and neither will the photos.

(I never built a virtual disk, but the rest of that is real. I made an ordinary database, ZIP, gzip, Word file, JPEG and PDF, kept only the fragments, and the usual software libraries wouldn't open any of them. Keep the fragments anyway. In my database 550 of 150,000 records were still intact, and a specialist could carve those out.)

The customer list does open. It's a CSV, plain text with one customer per line, so there's no structure to break. Out of 180,000 rows, 801 load cleanly. It isn't much, but it's something, and somebody starts phoning them.

They're still at it the next afternoon, when call number 255 turns strange. The name's right and the account number's right, and the person on the line has never lived at that address.

I didn't see that one coming. I'd run the rule over a CSV of 180,000 made-up records, and of the 801 clean rows it left me, **four had never been in the original file.** The first was row 255. When you join up fragments, the end of one lands against the start of the next. If both were cut mid-row, the front of one record fuses to the back of another, and now and then the result is a perfectly valid row about a person who doesn't exist. I repeated it with 40 generated files. All 40 had at least two of these, and across the lot it was 195 rows in 32,326. Your rate will depend on how long your rows are and how they're laid out.

You'd have noticed an empty database. This one loads.

## "Go back"

Stories can do that, so let's go back to the chat window. It's late, nobody has paid anything, and everyone is looking at you.

This time you don't upload anything. You ask how big the accounting disk is *now*.

Somebody checks. The original isn't there any more, only the `.wa` file next to where it used to be. It's 160 MB, and last month's storage report says the disk was 40 GB. If the published layout is right, that's your answer, for free, before saying a word to them. The 160 MB is all that was ever locked, and no key will bring back the rest. The size also tells you which mode you were hit with:

<table>
<thead>
<tr><th>Original</th><th>Fully encrypted</th><th>Partial mode</th><th>Header-only mode</th></tr>
</thead>
<tbody>
<tr><td>10 MiB</td><td>about 10 MiB</td><td>about 44 KiB</td><td>about 4 KiB</td></tr>
<tr><td>1 GiB</td><td>about 1 GiB</td><td>about 4 MiB</td><td>about 4 KiB</td></tr>
<tr><td>40 GiB</td><td>about 40 GiB</td><td>about 160 MiB</td><td>about 4 KiB</td></tr>
</tbody>
</table>

There's a second tell. CloudSEK's disassembly shows partial and header-only files starting with the text `WHARMOR2`, a different marker from fully encrypted ones, so the first few bytes in a hex viewer are worth a look. I worked both of these out from the report and haven't tried either on a real infection, so treat them as strong leads.

You check the next server too, because the report says affiliates can rebuild the payload in the middle of an intrusion, and two machines may have been hit in different modes. You keep them isolated while you look and work from a copy, because the report also says the thing sets itself to run again at logon or after a boot. Then you go back to those embarrassing old backups, and you look for snapshots it missed. CloudSEK calls snapshots the main recovery path, and says the payload goes after them too.

And if the room still wants a test decryption, fine. You pick the files. One well over a megabyte and one of the biggest you have, both with a clean copy to compare against, for each machine and each type of file that matters. They'll be able to read whatever you send, so choose big files you could live with them seeing. In this story that test fails in ten minutes, before any money has moved.

## The credits

The warning itself is older than this story. Coveware wrote in November 2025 that proof-of-life tests "almost never include large files", after a bug in [Obscura](https://www.veeam.com/blog/obscura-ransomware-data-loss-validation.html) ruined everything over 1 GB. In April 2026 Check Point found [VECT 2.0](https://research.checkpoint.com/2026/vect-ransomware-by-design-wiper-by-accident/) throwing away what it needed to decrypt three of the four chunks it encrypts in any file above 128 KB, while its ransom note offered to decrypt "up to 4 small files". And CloudSEK had already said that paying WhiteArmor wouldn't bring back what partial mode destroys. What I've added is how it gets past a test decryption, plus three things of my own: the count of real files, the made-up customers and the size check.

A real sample would settle it, for anyone who has one and a sealed-off lab machine they can throw away. Encrypt a 6 KiB file and a 6 MiB file with a partial-mode build, run the matching decryptor, and compare hashes. If both match, the published description is off and so is my story.

Everything I ran is here: [survive.py](/content/writeups/one-file-in-eight-comes-back-perfect/survive.py) for the rule, [corpus_sizes.py](/content/writeups/one-file-in-eight-comes-back-perfect/corpus_sizes.py) for the count, [formats.py](/content/writeups/one-file-in-eight-comes-back-perfect/formats.py) for the broken files and [stitched.py](/content/writeups/one-file-in-eight-comes-back-perfect/stitched.py) for the people who don't exist. None of it encrypts anything. It works on files it makes itself, plus public file listings that corpus_sizes.py downloads.

And if you're ever the one the whole room is looking at, send the big file.
