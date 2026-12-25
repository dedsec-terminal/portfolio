---
title: "The Ransomware Victim That Was Never Hacked"
slug: "the-ransomware-victim-that-was-never-hacked"
date: "2026-12-25"
description: "Three words went up on a gang's leak site to prove a point. The trackers turned them into a ransomware attack. This is their life story."
category: "misc"
tags:
  - threat-intel
  - ransomware
  - data-quality
  - case-study
published: true
---

It was three words long and it never hurt anybody.

```text
Verification for Gamblinglore.com
```

It was born on 27 October 2026, on the leak site of an extortion group called WhiteArmor, which is a rough neighbourhood for a sentence like that. The posts next door had victims and gigabytes. This one had a domain name and an errand to run.

Before the day was out it was a ransomware victim, and soon after that it was an attack.

## A respectable birth

The parents were reporters. Gambling Lore, a news site, had been covering a breach at a casino called Gamdom, and it was talking to somebody who said they represented WhiteArmor. Anybody can say that. So the reporters asked them to demonstrate control of the leak site, and a page went up with those three words on it.

It's the same trick as adding a DNS record to show you own a domain, and I think it was good work. Gambling Lore [explains the exchange](https://gamblinglore.com/gamdom-hacker-and-whitearmor-speak-to-gambling-lore-about-15m-ransom) in the interview it published that morning, at 05:36 UTC, and quotes the page.

So the sentence did its job and could have retired at breakfast. The trouble is that it had already been seen.

## It gets a job it never applied for

At 03:07 UTC, two and a half hours before the interview came out, the tracker ransomware.live had logged a new WhiteArmor victim. The victim's name was ["Verification"](https://www.ransomware.live/id/VmVyaWZpY2F0aW9uQFdoaXRlYXJtb3I). About an hour later it logged another one, called "gamblinglore". Same three words, two victims. My guess is that the page got renamed in between.

![Is This a Pigeon meme: leak site trackers look at a page reading Verification for Gamblinglore.com and ask, is this a ransomware victim?](/content/writeups/the-ransomware-victim-that-was-never-hacked/meme-pigeon.webp)

You can see how it happens. A tracker watches a leak site, a new page appears, and on a leak site new pages are victims. It's a good rule nearly every time.

## It acquires a motive

Next came DeXpose, with an article dated the same day: [Whitearmor Ransomware Attack on Verification](https://www.dexpose.io/whitearmor-ransomware-attack-on-verification/). Verification is a company now. According to the article the group "issued a public extortion notice, threatening to release sensitive data unless the company initiates negotiations".

The part I keep going back to is further down the same page. There's a field for the threat actor's statement, and it quotes the source in full:

> "Verification for Gamblinglore.com"

The threat and the thing it was supposedly based on, a few lines apart. If anyone had read both, that would have been the end of it. I can't see inside any of these systems, so this is a guess, but it reads to me like a template filling in its own blanks with nobody at the desk.

On 28 October Breachsense gave the sentence a [Data Breach Report](https://www.breachsense.com/breaches/gamblinglore-data-breach/) of its own. "Victim: gamblinglore.com", it says, "Claimed By: WhiteArmor". There's a line underneath about claims being unverified, which is decent of them, but it doesn't fit. An unverified claim is one that might be false. Here nobody had made one.

![Eugene de Blaas's painting of three women sewing and whispering together while a man with a mandolin listens from behind the door](/content/writeups/the-ransomware-victim-that-was-never-hacked/gossips-blaas.webp)

Eugene de Blaas painted [this one](https://commons.wikimedia.org/wiki/File:Eugene_de_Blaas_The_Friendly_Gossips.jpg) in 1901 and called it *The Friendly Gossips*. Look at the man behind the door. He's caught half of a conversation that wasn't meant for him, and by tonight the whole street will have it.

To be fair to everyone listening at this particular door, it's one sentence. It says very little about the thousands of other listings these services handle.

## It has a cousin

The sentence wasn't the only odd thing on the leak site that day. In the evening WhiteArmor put up a page titled "Kucoin", after the crypto exchange. [RansomLook kept the text](https://www.ransomlook.io/group/whitearmor), and with the swearing trimmed it goes:

> Dear Kucoin, We are NOT a hacktivist group. We focus mainly on data extortion & ransomware

Below that is a link to a KuCoin news flash from the same afternoon, headlined "Hacktivist group WhiteArmor claims to have stolen 15.42 million Gamdom accounts". It's a letter to the editor. A criminal gang was offended by a headline.

KuCoin has [its own Data Breach Report](https://www.breachsense.com/breaches/kucoin-data-breach/) now too, with the same date on it as our sentence's. I can't find any claim in that post that KuCoin was breached, and Proven Data, whose [profile of the group](https://www.provendata.com/blog/whitearmor-extortion-group) quotes the same post, doesn't mention one. That doesn't prove KuCoin has never had an incident. It only means this isn't evidence of one.

That makes two organisations that became victims of a gang by writing about it.

## The census

After that I didn't trust the headcount, so I went through all 42 entries on ransomware.live's [WhiteArmor page](https://www.ransomware.live/group/whitearmor) by hand. (The KuCoin letter isn't on this one.)

Four aren't victims at all. Our sentence is there twice. There's an announcement of the group's new web address. And there's "Project Trojan Horse", which is a job advert for insiders and people selling network access. The recruitment ad is on the victim list.

That leaves 38, and then the repeats start falling out. Foxconn is there under two spellings, and so is J.B. Hunt. Gamdom and wagyu.xyz each got a sequel. ClickBus and the hospital network Einstein have an entry each and then share a third. One group of Colombian clinics fills four rows.

I end up at 30 organisations. If you'd rather count each clinic, it's 33. One of the 30 is redacted, and I took it as real. Another is CloudSEK, whose listing is unproven and [gets its own post](/writeups/a-leak-site-is-not-a-witness).

None of this makes the gang harmless. I found nine of those organisations acknowledging a security incident after they were listed: [Maersk](https://www.maersk.com/news/articles/2026/11/11/it-security-incident), [J.B. Hunt](https://www.yahoo.com/news/us/articles/multiple-class-action-suits-filed-205026808.html), [Foxconn](https://bleepingcomputer.com/news/security/foxconn-confirms-security-breach-after-hackers-demand-15-million), [Ardian](https://news.bgov.com/private-equity/ardian-says-it-was-victim-of-major-cybersecurity-incident-1), [Einstein](https://www.metropoles.com/sao-paulo/einstein-confirma-novo-ataque-hacker-e-acesso-a-dados-de-pacientes), [ClickBus](https://diariodotransporte.com.br/2026/12/22/clickbus-confirma-ataque-cibernetico-e-vazamento-de-dados-passageiros-devem-ficar-atentos-a-golpes-mas-passagens-compradas-continuam-validas/), [Gamdom](https://gamblinglore.com/inside-gamdoms-breach-felix-romer), [wagyu.xyz](https://x.com/PerpetualCow/status/2115384084478185875) and [JELD-WEN](https://www.dwmmag.com/2026/12/01/jeld-wen-reports-data-security-incident-ransomware-claims-remain-unverified/), whose notice may be about something else. Most of them don't name WhiteArmor. I'm not going to print the names of the ones who've said nothing, because they've been put on enough lists.

Even 30 isn't a victim count, though. It's how many organisations the gang has named, whether or not it's telling the truth, and admitting to an incident doesn't confirm the gang's version of it. The real number could just as easily be higher, since a victim who pays early may never be listed at all. My complaint is only that "42 victims" is a count of rows.

Others have run into the same thing. Proven Data wrote in November that WhiteArmor totals "count posts, not victims". Researchers at Fraunhofer SIT [merged two trackers](https://arxiv.org/html/2605.24559) and threw out 498 of 28,127 entries because they held no incident information, about 1.8%.

## It settles down inside a statistic

Up to here you could call this pedantry. Trackers say they list claims, everyone knows it, where's the harm?

Our sentence has moved again, though. Breachsense's [page on WhiteArmor](https://www.breachsense.com/ransomware-groups/whitearmor/) counts 31 victims and says the figure "counts organizations". One of them is in "Media". It also says 48.4% of the group's victims had employee credentials leak in the year before they were listed, which is the kind of number that ends up on a slide.

The page only shows the 20 newest names, so I can't prove who the media company is. Its own report calls Gambling Lore a "gambling and gaming media company", and nothing else on ransomware.live's list looks like media to me. The only other candidate I can see is Disney, because the group claimed a Disney staff directory in an early recruitment post. That post was archived a day before the first WhiteArmor victim Breachsense says it recorded, so I don't think it's the one.

If I'm right, three words that were written to help a reporter check a source are now a small part of the evidence for how ransomware victims get compromised. Breachsense does say it doesn't know whether those credentials were how the group got in. Nobody had to lie anywhere along the way. Each step only had to trust the one before it and drop a little context.

## I try to stop it at the door

I wanted to know how hard this would have been to catch, so I wrote the dumbest filter I could. A post goes straight through only if it mentions an amount of something and also mentions taking or leaking it. Everything else waits for a human.

```python
import re

AMOUNT = re.compile(
    r"\d[\d,.]*\s?(?:k|m|million|gb|tb|mb|records?|users?|employees?|patients?"
    r"|customers?|accounts?|files?|rows|emails?|orders?|drivers?|people)\b", re.I)
TAKING = re.compile(
    r"\b(?:we (?:hold|have|took|stole|exfiltrated|breached|gained|obtained|downloaded)"
    r"|exfiltrat|stolen|leak(?:ed|ing)?|dump|database|compromis)", re.I)

def needs_a_human(post: str) -> bool:
    return not (AMOUNT.search(post) and TAKING.search(post))

assert needs_a_human("Verification for Gamblinglore.com")
assert needs_a_human("Hi! We now have a clearnet domain for easy-access.")
assert not needs_a_human("We hold 40 GB of internal data, including 12,000 customers.")
```

I ran it over RansomLook's archive, which has 46 posts because it also keeps things like the gang's new addresses, the KuCoin letter and its reply to CloudSEK. Nine of the 46 aren't about a victim. The filter held 18 for a human and all nine were among them, which looks great until you check why it caught KuCoin.

The link in that post says "steal". My filter looks for "stolen". If the gang had pasted in the headline and not the link, "stolen 15.42 million Gamdom accounts" would have walked right past me and I'd have built the same machine I'm complaining about.

So please don't take the code home as a fix. I wrote it after reading the posts, for one gang's writing style, and it still got lucky. What it does show is the price of checking: for this whole group, over two months, a person would have had to read 18 short posts.

## Where it lives now

As of 25 December all four entries are still up: two on ransomware.live, one at DeXpose and one at Breachsense.

The trackers are upfront about what they are. ransomware.live calls itself ["only an inventory of claims"](https://www.ransomware.live/disclaimer) and [asks the press](https://www.ransomware.live/press_media) not to present listings as confirmed breaches. RansomLook [says much the same](https://www.ransomlook.io/about). I leaned on both all the way through this, and they're good.

What gets lost is the caveat. "Listed" turns into "claimed", "claimed" turns into "hit by", and by then nobody has the original page open. If you're about to quote one of these numbers, open the page. It takes a minute, and sometimes it's three words long.

Somewhere, someone filling in a vendor form about a small news site is going to search its name, find the words "Data Breach Report" and tick a box. They won't read the original post. I hope this turns up next to it.
