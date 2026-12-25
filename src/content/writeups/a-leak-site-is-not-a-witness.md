---
title: "A Leak Site Is Not a Witness"
slug: "a-leak-site-is-not-a-witness"
date: "2026-12-25"
description: "Five days after CloudSEK exposed its affiliate panel, WhiteArmor claimed to have robbed CloudSEK. What the public evidence supports, what it doesn't, and what would settle it."
category: "forensics"
tags:
  - case-study
  - threat-intel
  - ransomware
  - source-evaluation
published: true
---

On 17 December 2026 CloudSEK published [Cracks in the Armor](https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations), a teardown of the private panel that a new extortion crew called WhiteArmor gives its affiliates. Five days later an entry appeared on WhiteArmor's leak site. Its title was [Cracks in the Cloud....](https://www.ransomware.live/id/Q3JhY2tzIGluIHRoZSBDbG91ZC4uLi5AV2hpdGVhcm1vcg), and the company it named was CloudSEK.

It's a good joke, and that is the first problem with it. A headline that neat makes the story feel finished: researchers expose gang, gang hacks researchers, the end. A story that tidy travels faster than the word "alleged". So I went looking for the part where somebody shows it happened.

I haven't found that part. As I write this, the breach is a **claim**. I'm setting out the evidence as exhibits, and each one ends with what it can carry and what it can't.

![Caravaggio, The Incredulity of Saint Thomas, showing Thomas pushing a finger into the wound while two others lean in to look](/content/writeups/a-leak-site-is-not-a-witness/plate-caravaggio.webp)
*Caravaggio, The Incredulity of Saint Thomas (c. 1601-1602). Public domain, via Wikimedia Commons. The patron saint of asking for a sample.*

```mermaid
%% Nine days in December
flowchart LR
  A["17 Dec<br/>CloudSEK publishes the panel report"]:::info --> B["18 Dec<br/>WhiteArmor posts a rebuttal"]:::warn
  B --> C["22 Dec<br/>Leak site lists CloudSEK, 18GB claimed"]:::danger
  C --> D["By 23 Dec<br/>17 IP addresses added to the report"]:::info
  D --> E["23 Dec<br/>CEO describes an attack campaign"]:::warn
  E --> F["25 Dec<br/>Unnamed sources deny a breach"]:::neutral
```

## Exhibit A: the listing

The post claims 18GB. It says that includes 143 mapped internal services with environment variables and credentials, AWS configuration, 4,860 training academy records containing 1,797 email addresses, a MongoDB Atlas admin connection, HubSpot and Salesforce data, and internal documents taken "via a Gotenberg auth bypass".

That is a specific list, and specific lists are persuasive. They're also cheap to write. What matters is whether any line can be checked from outside, so I tried the most technical one. Gotenberg is a real document conversion service, and its [configuration page](https://gotenberg.dev/docs/configuration) shows basic auth and OIDC auth both defaulting to `false`. Its [advisory list](https://github.com/gotenberg/gotenberg/security/advisories) for 2026 includes several serious unauthenticated bugs. So the detail is plausible. But the listing gives no version, endpoint or CVE, and "auth bypass" is a slightly odd phrase for a service whose authentication is off until the operator turns it on. I can't connect it to anything.

The items also aren't equal. Academy records would be a training platform problem. Live credentials for 143 internal services would be a very bad day. "18GB" covers both, and tells you nothing about which one you're looking at.

The listing makes further allegations about private conversations. I'm leaving those out, because the only source is the group making the threat.

> **Carries:** WhiteArmor wants people to believe it has this data.
>
> **Doesn't carry:** that the data is real, recent, from production, or CloudSEK's.

## Exhibit B: the author's record

If the only witness is the accused, check the witness. WhiteArmor's record cuts both ways, which makes it more interesting than "criminals lie".

**Against it.** On 18 December the group answered the panel report. The encryptor CloudSEK found, it said, had "never been used against any victim". It was "there for no particular reason", because "data extortion is all we do" ([quoted by DataBreaches.net](https://databreaches.net/2026/12/23/cloudsek-allegedly-hit-by-cyberattack-whitearmor-hackers-claim-data-theft/)).

Its own older posts, [archived by RansomLook](https://www.ransomlook.io/group/whitearmor), don't fit "all we do". One archived on 21 October says "Our ransomware is nearly complete". One from 27 October says "We focus mainly on data extortion & ransomware". To be fair to a group I don't much want to be fair to, a post from 2 December does match the rebuttal: "We focus on data extortion, rather than ransomware." None of them shows the encryptor being used.

Then there are the clinics. [ZenoX examined a server](https://zenox.ai/en/operation-whitearmor/) used against Colombian clinics under the WhiteArmor name, and found scripts that had erased databases and backups at three of them, behind a message reading "WHITEARMOR WAS HERE". ZenoX couldn't say whether that operator was the core group or an affiliate. Either way, extortion isn't all that has been done under that name.

The rebuttal is useful for a different reason. By writing about "the ransomware found on our affiliate page" and calling the build "riddled with bugs", the group confirmed that it has an affiliate page with ransomware on it. Whatever the reply was meant to do, it ended up supporting that part of the report.

**For it.** Some of this group's leak site entries do turn out to have something behind them. Take the repeats and announcements off [ransomware.live's WhiteArmor page](https://www.ransomware.live/group/whitearmor) and it names 28 organisations besides CloudSEK. (I [counted them separately](/writeups/the-ransomware-victim-that-was-never-hacked).) At least nine have publicly acknowledged some kind of security incident, including [Maersk](https://www.maersk.com/news/articles/2026/11/11/it-security-incident), [Foxconn](https://bleepingcomputer.com/news/security/foxconn-confirms-security-breach-after-hackers-demand-15-million) and [ClickBus](https://diariodotransporte.com.br/2026/12/22/clickbus-confirma-ataque-cibernetico-e-vazamento-de-dados-passageiros-devem-ficar-atentos-a-golpes-mas-passagens-compradas-continuam-validas/). Most of those statements don't name WhiteArmor, and several describe something narrower than the group claims. I found none that denied an incident on the record.

> **Carries:** the claim deserves a real investigation. Waving it away because criminals wrote it would be lazy.
>
> **Doesn't carry:** this claim. Nine acknowledged incidents, most of them not attributed to WhiteArmor, don't confirm a tenth. And this listing has a motive the others lack: the company it names had just embarrassed the group in public.

## Exhibit C: what CloudSEK has said

On 23 December chief executive Rahul Sasi wrote on LinkedIn: "Massive AI attack on us." He said the group wanted the report deleted, that the company wouldn't back down, and that it had passed what it knew to law enforcement ([IANS](https://ianslive.in/cloudsek-allegedly-hit-by-cyberattack-hackers-claim-data-theft--20261223155202)). On 25 December [Inc42 reported](https://inc42.com/buzz/cloudsek-ceo-alleges-ai-driven-attack-campaign-after-exposing-ransomware-group/) that sources close to the company denied WhiteArmor got into its systems. CloudSEK hadn't answered the outlet's questions.

Read those carefully and there's a gap. An attack campaign is an attempt. The quoted part of the statement doesn't say whether the attempt worked. The denial does, but nobody has put a name to it.

I don't read anything into that. A company facing a claim like this may need time to check before it can say anything precise, and missing one outlet's deadline proves nothing. I've also only read the LinkedIn post as the press quoted it, so I may be missing a line. In what I could find, nobody at CloudSEK has said on the record whether anything was accessed.

> **Carries:** CloudSEK says it is under attack and connects that to the report.
>
> **Doesn't carry:** a confirmation, or an on-the-record denial.

## Exhibit D: the page that changed

This is the one I didn't expect. I pulled four Wayback Machine captures of CloudSEK's report and compared the text.

<table>
<thead>
<tr><th>Capture (UTC)</th><th>IP address table</th><th>Visible date on page</th></tr>
</thead>
<tbody>
<tr><td><a href="https://web.archive.org/web/20261217125448/https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations">17 Dec, 12:54</a></td><td>absent</td><td>17 December</td></tr>
<tr><td><a href="https://web.archive.org/web/20261218141044/https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations">18 Dec, 14:10</a></td><td>absent</td><td>17 December</td></tr>
<tr><td><a href="https://web.archive.org/web/20261221080208/https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations">21 Dec, 08:02</a></td><td>absent</td><td>17 December</td></tr>
<tr><td><a href="https://web.archive.org/web/20261223125733/https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations">23 Dec, 12:57</a></td><td><strong>17 addresses</strong></td><td>17 December</td></tr>
</tbody>
</table>

Between the third and fourth captures a section called "IAVs" appeared, which is CloudSEK's shorthand for initial attack vectors. It lists 17 IP addresses and says "the attacker used residential broadband proxy to run these attacks", with AI agents used "for infiltration". The visible date still says 17 December and I could see no update note, though the page's metadata does record a modification on 23 December at 07:09 UTC.

I wouldn't read anything sinister into that. People edit live reports during live incidents. But it matters twice. Someone who read the report on the 18th and someone who read it on the 23rd saw different documents under the same visible date. And [at least one careful write-up](https://shattered.io/cloudsek-ceo-alleges-ai-attack-whitearmor-18gb-claim-143-services-dec-25/) says no outlet reported what artifacts CloudSEK saw. This list may be some of them, sitting at the bottom of an article everybody had already read.

I checked the addresses against RIPE routing data. All 17 sit on the networks of US broadband and satellite internet providers, which fits the residential proxy explanation. For 16 of them the network matches the label in the table. The exception, sixth in the table, is labelled Comcast but is announced by SpaceX's Starlink network.

I'm not reprinting them. They most likely belong to households whose connection was borrowed, and blocking them does little once the attacker rotates.

> **Carries:** CloudSEK published 17 addresses it links to the attacker. The timing suggests they relate to the campaign against it.
>
> **Doesn't carry:** who was being attacked, because the page doesn't say, or whether anything got in. A list of who knocked isn't a record of who entered.

## Exhibit E: CloudSEK's own yardstick

The fairest test I could find was written by CloudSEK. In March 2025 it reported that someone was selling data taken from Oracle Cloud. Oracle denied a breach the same day. CloudSEK stood by its report and published [a follow-up](https://www.cloudsek.com/blog/part-2-validating-the-breach-oracle-cloud-denied-cloudseks-follow-up-analysis) setting out its evidence. Was the server production? Did the sample match real customers? What had the actor shown?

Here are those questions, pointed the other way.

<table>
<thead>
<tr><th>Test CloudSEK applied to Oracle</th><th>What it reported then</th><th>What is public now</th></tr>
</thead>
<tbody>
<tr><td>Is the system real and in production?</td><td>Matched the login host to production documentation</td><td>Product names only (AWS, MongoDB Atlas, HubSpot and so on). No hostname or instance to check</td></tr>
<tr><td>Do sample records match real customers?</td><td>Matched domains to known tenants</td><td>No independent check that I could find</td></tr>
<tr><td>Can the actor prove access?</td><td>Actor left a text file on the live host</td><td>One tracker, Ransom-DB, <a href="https://cve.now/SZB-bd4c5e65a1">mentions</a> a leak link and alleged chat screenshots. I haven't opened them and found no independent check</td></tr>
<tr><td>Is the sample too large to fake easily?</td><td>10,000 lines, more than 1,500 organisations</td><td>18GB claimed. I found no published verification</td></tr>
<tr><td>Have outside researchers confirmed it?</td><td>CloudSEK said others had</td><td>None that I could find</td></tr>
</tbody>
</table>

By the standard CloudSEK used on Oracle, the claim against CloudSEK isn't proven. By the same standard, a denial wouldn't close it either. That's a good standard. It should survive being inconvenient.

There's a closer precedent too, and it's CloudSEK's own. In December 2022 somebody on criminal forums claimed to have broken into the company. CloudSEK opened a [public incident log](https://www.cloudsek.com/blog/cyber-security-incident-at-cloudsek) and put a time on each update. About three and a half hours after the first entry it published a table, with the attacker's claims on one side and its own comment beside each one. Jira access was "correct and validated". Database, VPN and platform access were denied, and it said where the screenshots had really come from. The log even corrects itself: the first entry says a password was compromised, and a later one says it wasn't, and that stolen session cookies were the likely cause.

That's the best answer to a leak claim I found while writing this, and it's the kind I'd like to read here. It says nothing about whether the new claim is true. It does mean some CloudSEK files were taken once before, so if a sample ever surfaces, check the dates in it first.

I haven't downloaded the files, and I'm not going to. If they're real, they contain other people's data, and "I was checking" doesn't help the 1,797 people whose email addresses might be in there. That limits what I can conclude, and I'm fine with the limit.

## If you're a customer

You don't have to wait for the truth to do the cheap things.

1. List every key, token, webhook and integration you share with the vendor, and rotate them. If the claim is false you've lost an afternoon.
2. Ask questions that have answers. "Were you breached?" gets you a paragraph. "Was any system holding our data or credentials accessed, how do you know, and how far back do your logs go?" gets you information.
3. Expect phishing that uses this story. A fake CloudSEK breach notice would work well this week whether or not there was a breach.

## Where I land

WhiteArmor is publicly targeting CloudSEK, and the title of the listing points straight at the panel report. CloudSEK says it is under active attack for the same reason. Whether anyone got in is **not established**.

I have no evidence that WhiteArmor accessed any CloudSEK system, large or small, and I'm not going to guess at one. The only source for every item on that list is the group that wrote it.

## What would change my mind

**Towards a breach:** a named CloudSEK statement or a regulator filing. Several unrelated customers confirming records that only CloudSEK held. A respected third party describing a sample without redistributing it.

**Away from one:** a named, specific denial that says which logs were reviewed. Evidence that the files were old, public, or taken from somebody else.

**Not moved by:** a bigger number of gigabytes, another countdown, or a better pun.

*Facts checked on 25 December 2026. If CloudSEK or an investigator publishes something firmer, I'll update this page and label the update.*
