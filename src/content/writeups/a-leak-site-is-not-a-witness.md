---
title: "The Joke Was Too Good: Nine Days of CloudSEK and WhiteArmor"
slug: "a-leak-site-is-not-a-witness"
date: "2026-12-25"
description: "Nine days of public record on WhiteArmor's claim that it robbed CloudSEK, read in order, to find out whether anyone ever shows that it happened."
category: "forensics"
tags:
  - case-study
  - threat-intel
  - ransomware
  - source-evaluation
published: true
---

This story arrived already finished.

CloudSEK, a threat intelligence company, takes apart the private panel of an extortion gang called WhiteArmor and publishes the tour as *Cracks in the Armor*. Five days later the gang puts CloudSEK on its leak site, under the title *Cracks in the Cloud....*

You have to give them the joke. Researchers poke gang, gang bites back, and the headline writes itself. It only needs one more paragraph, the one where somebody shows that it happened.

So I went through it a day at a time, in the order things became public, looking for that paragraph.

## Thursday, 17 December

CloudSEK publishes [its report](https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations). It walks through the panel WhiteArmor gives its affiliates, encryptor included, and points out that some of its modes wreck files so badly that paying won't bring them back. (That detail bothered me enough to [test the maths on its own](/writeups/one-file-in-eight-comes-back-perfect).)

If your whole business is being feared, this is a bad day at work.

There's a much older version of this scene. In the Mahabharata, Krishna walks into the Kaurava court as an envoy and tells a room full of armed men what they don't want to hear. Duryodhana's response is to try to have him tied up.

![Print of Raja Ravi Varma's Kaurava court scene: a prince stands with his sword drawn, an old man holds his head in his hand, and Krishna, seated on the right, holds back his companion's sword arm](/content/writeups/a-leak-site-is-not-a-witness/envoy-ravi-varma.webp)
*Raja Ravi Varma's Krishna as Envoy, from a colour print dated 1905. Public domain, via Wikimedia Commons.*

Ravi Varma gives you a sword out on each side and an old man in the middle with his head in his hand. The messenger hasn't even got up. He's reaching across to hold back his own friend's sword arm.

## Friday, 18 December

The gang writes back.

![Ilya Repin's painting of Zaporozhian Cossacks crowded around a table, roaring with laughter as a scribe writes their letter](/content/writeups/a-leak-site-is-not-a-witness/cossacks-repin.webp)
*As the legend goes, these Cossacks are answering a sultan who told them to surrender. Ilya Repin took from 1880 to 1891 to paint them laughing about it (public domain, Wikimedia Commons).*

The encryptor CloudSEK found, they say, has "never been used against any victim". It's "there for no particular reason". The build is "riddled with bugs", and anyway "data extortion is all we do" ([quoted by DataBreaches.net](https://databreaches.net/2026/12/23/cloudsek-allegedly-hit-by-cyberattack-whitearmor-hackers-claim-data-theft/)).

Read it again, though, and it gives something away. They're talking about "the ransomware found on our affiliate page". So there is an affiliate page, and there is ransomware on it. As rebuttals go, it does CloudSEK a favour.

Then I went to check "all we do" against [the group's own archived posts](https://www.ransomlook.io/group/whitearmor). One archived on 21 October: "Our ransomware is nearly complete". One from 27 October: "We focus mainly on data extortion & ransomware". By 2 December, to be fair to them, it's back to "data extortion, rather than ransomware". And [ZenoX examined a server](https://zenox.ai/en/operation-whitearmor/) used against Colombian clinics under the WhiteArmor name, where scripts had wiped databases and backups at three of them and left the message "WHITEARMOR WAS HERE". ZenoX couldn't tell whether that was the core group or an affiliate. None of this shows the encryptor being used on anyone. It only makes "all we do" hard to believe.

So the gang isn't reliable even about itself, and it would be easy to stop there.

But some of its list has something underneath. I [counted it by hand in another post](/writeups/the-ransomware-victim-that-was-never-hacked). Leaving out CloudSEK and one redacted entry, [ransomware.live's page](https://www.ransomware.live/group/whitearmor) names 28 organisations, and at least nine of them have publicly acknowledged some kind of security incident. Most of those statements don't mention WhiteArmor, and several describe something smaller than the group claimed. Still, I found none that denied an incident on the record.

They exaggerate, then, and sometimes they're exaggerating about something real. Neither "it's true" nor "it's nonsense" is safe.

## Tuesday, 22 December

[The listing](https://www.ransomware.live/id/Q3JhY2tzIGluIHRoZSBDbG91ZC4uLi5AV2hpdGVhcm1vcg) goes up. 18GB, it says. 143 internal services with their environment variables and credentials. AWS configuration. 4,860 training academy records with 1,797 email addresses. A MongoDB Atlas admin connection, HubSpot and Salesforce data, internal documents taken "via a Gotenberg auth bypass".

A list that specific feels like evidence, so I took the most technical line and tried to break it.

Gotenberg is a real document conversion service. Its authentication is [off by default](https://gotenberg.dev/docs/configuration), which makes "auth bypass" a slightly odd way to describe getting in. It has also had [serious unauthenticated bugs](https://github.com/gotenberg/gotenberg/security/advisories) this year, which makes the line plausible again. The listing gives no version, no endpoint and no CVE. After all that, the only thing I can confirm is that Gotenberg exists.

The rest has the same problem. Academy records leaking would be an awkward week. Live credentials for 143 internal services would be a disaster. "18GB" covers both and won't tell you which one you're looking at.

The listing also makes allegations about private conversations. I'm leaving those out, because the only source is the group making the threat.

## Wednesday, 23 December

CloudSEK's chief executive, Rahul Sasi, writes on LinkedIn: "Massive AI attack on us." He says the gang wants the report taken down, that the company won't back down, and that law enforcement has what they know ([IANS](https://ianslive.in/cloudsek-allegedly-hit-by-cyberattack-hackers-claim-data-theft--20261223155202)). I've only seen the post as the press quoted it.

Something quieter had happened to the report itself. I pulled four archived copies and compared them:

- [17 December, 12:54](https://web.archive.org/web/20261217125448/https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations): the report
- [18 December, 14:10](https://web.archive.org/web/20261218141044/https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations): the same report
- [21 December, 08:02](https://web.archive.org/web/20261221080208/https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations): still the same
- [23 December, 12:57](https://web.archive.org/web/20261223125733/https://www.cloudsek.com/blog/whitearmor-ransomware-affiliate-panel-inside-extortion-operations): the report, plus 17 IP addresses

Somewhere between the third copy and the fourth, a new section had appeared, titled "IAVs", CloudSEK's shorthand for initial attack vectors. It says "the attacker used residential broadband proxy to run these attacks" and that AI agents were used "for infiltration". The date on the page still says 17 December and I couldn't see an update note, but the page's metadata says it was last modified on the 23rd at 07:09 UTC.

I don't think that's sinister. People edit live reports in the middle of live incidents. It does mean that two people can have read "the CloudSEK report" and read different documents. And [one careful write-up](https://shattered.io/cloudsek-ceo-alleges-ai-attack-whitearmor-18gb-claim-143-services-dec-25/) says no outlet reported what artifacts CloudSEK saw, while some of them may have been sitting at the bottom of an article everybody had already finished.

I looked the addresses up in RIPE's routing data. All 17 belong to US broadband and satellite providers, which fits the residential proxy explanation. One is labelled Comcast and is really Starlink. I'm not reprinting them, because they most likely belong to households whose connection got borrowed.

So was this my proof? It's a list of who was knocking. The page doesn't say whose door, and it doesn't say whether anyone got in. An attack campaign is an attempt. Duryodhana's attempt failed, but that's the epic, and I can't borrow its ending. Nothing in the quotes I could find says how this one went.

## Friday, 25 December

[Inc42 reports](https://inc42.com/buzz/cloudsek-ceo-alleges-ai-driven-attack-campaign-after-exposing-ransomware-group/) that sources close to CloudSEK deny WhiteArmor got into its systems. The sources have no names, and the company hadn't answered the outlet's questions.

That's where the public record stops. The gang says yes and shows a list. Unnamed people say no. The company says it's under attack, which isn't an answer to the question. I don't hold the silence against them, because being precise takes time and one missed media deadline means nothing. But that's all nine days, and the paragraph isn't in any of them.

I did find out what that paragraph looks like when somebody sits down and writes it. It's on a page from four years earlier.

## 6 December 2022

This has happened to CloudSEK before. Somebody turns up on criminal forums claiming to have its database, its VPN, its source code, the lot.

At 16:30 GMT the company opens [a public log](https://www.cloudsek.com/blog/cyber-security-incident-at-cloudsek) and starts putting times on its updates. Less than three and a half hours in, it publishes a table: each thing the attacker claims on one side, its own comment beside it. Jira access? "This is correct and validated." Database? No, and here's where that screenshot really came from. The log even corrects itself. The first entry says a password was stolen, and a later one says it wasn't, and that they suspect session cookies.

It's the best answer to a leak claim I found while writing this, and it came from the same company.

They know the other side of the table too. In March 2025 CloudSEK reported that someone was selling Oracle Cloud data. Oracle denied it the same day, and CloudSEK [published the tests it had run](https://www.cloudsek.com/blog/part-2-validating-the-breach-oracle-cloud-denied-cloudseks-follow-up-analysis). Is the system real and in production? Do the sample records match real customers? Can the actor prove access? Has anyone outside confirmed it?

Now put the same four questions to WhiteArmor's list. It names products and no hosts. I can't find an independent check of any sample. One tracker, Ransom-DB, [mentions](https://cve.now/SZB-bd4c5e65a1) a leak link and alleged chat screenshots, which I haven't opened. Nobody outside has confirmed it that I could find. By CloudSEK's own standard, the claim against CloudSEK isn't proven, and by the same standard an anonymous denial doesn't close it.

## Two endings

I don't have the ending, so you can have both.

In the first one, a statement comes out with a name on it, or a regulator filing does. Or a few customers who have never met each other recognise records that only CloudSEK held. The joke becomes the headline it always wanted to be, and I come back here and say so at the top.

In the second, somebody at CloudSEK says no on the record and says which logs they read to be sure. Or a sample surfaces and it's old. That's possible, since some files did leave the building in 2022, so check the dates first. The story gets a quiet correction that almost nobody reads.

I don't know which of those we're living in. I haven't downloaded the files to find out and I won't. If they're real, they're full of other people's data, and "I was only checking" is no comfort to 1,797 people with their email addresses in there.

If CloudSEK is one of your vendors, you don't need the ending anyway. Rotate every key, token and webhook you share with them, and if it was all a bluff you've lost an afternoon. Ask them "was any system holding our data accessed, how do you know, and how far back do your logs go?", because "were you breached?" only gets you a press statement. And warn your people about phishing. A fake CloudSEK breach notice would work beautifully this week, whichever ending is true.

*Checked against public sources on 25 December 2026. If something firmer comes out, I'll update this page and label the update.*
