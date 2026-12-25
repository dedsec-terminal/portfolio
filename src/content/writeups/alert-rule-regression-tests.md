---
title: "The Alert That Was Right About Antarctica"
slug: "alert-rule-regression-tests"
date: "2026-11-22"
description: "An impossible-travel rule walks through its own regression tests, including the one it passed for completely the wrong reason."
category: "forensics"
tags:
  - detection-engineering
  - alerting
  - regression-testing
  - siem
published: true
---

I'm an impossible-travel rule. You don't know me, but if your account ever signs in from two faraway places in the same half hour, I'm the one who wakes somebody up.

This is a post about regression tests for alert rules, told by the rule. My team and `demo-user-17` are made up. The tests are all on this page, so paste them into Python and see if I'm lying.

My job fits in a sentence. Somebody hands me two successful sign-ins for one account, and if they're no more than thirty minutes apart and more than five hundred kilometres apart, I shout. I've never seen a map. I get four numbers and two timestamps, and I believe all of them.

That last part is how I got into trouble.

## All of me

This is my whole body, plus the three tests I was born with. It needs Python 3.11 or later.

```python
from dataclasses import dataclass
from datetime import datetime
from math import asin, cos, isfinite, radians, sin, sqrt


@dataclass
class SignIn:
    account: str
    timestamp: str
    latitude: float | None = None
    longitude: float | None = None


def evaluate(pair: tuple[SignIn, SignIn]) -> str:
    first, second = pair
    if first.account != second.account:
        return "no-alert"
    if first.latitude is None or first.longitude is None:
        return "incomplete"
    if second.latitude is None or second.longitude is None:
        return "incomplete"
    coordinates = (first.latitude, first.longitude, second.latitude, second.longitude)
    if any(not isfinite(value) for value in coordinates):
        return "incomplete"
    if any(abs(value) > limit for value, limit in zip(coordinates, (90, 180, 90, 180))):
        return "incomplete"
    try:
        start, end = (datetime.fromisoformat(event.timestamp) for event in pair)
    except ValueError:
        return "incomplete"
    if start.utcoffset() is None or end.utcoffset() is None or end < start:
        return "incomplete"
    if (end - start).total_seconds() > 30 * 60:
        return "no-alert"
    lat1, lon1, lat2, lon2 = map(radians, coordinates)
    a = sin((lat2 - lat1) / 2) ** 2
    a += cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    distance_km = 2 * 6371 * asin(sqrt(min(1, a)))
    if distance_km > 500:
        return "alert"
    return "no-alert"


def test_positive_case():
    first = SignIn("demo-user-17", "2026-11-22T09:12:00Z", 42.25, -73.79)
    second = SignIn("demo-user-17", "2026-11-22T09:24:00Z", 51.51, -0.13)
    assert evaluate((first, second)) == "alert"


def test_negative_case():
    first = SignIn("demo-user-17", "2026-11-22T10:03:00Z", 42.25, -73.79)
    second = SignIn("demo-user-17", "2026-11-22T10:07:00Z", 42.25, -73.79)
    assert evaluate((first, second)) == "no-alert"


def test_missing_field_case():
    first = SignIn("demo-user-17", "2026-11-22T11:00:00Z", 42.25, -73.79)
    second = SignIn("demo-user-17", "2026-11-22T11:05:00Z")
    assert evaluate((first, second)) == "incomplete"
```

The first test is Hudson, New York, and then London twelve minutes later, so I shout. The second is Hudson twice, four minutes apart, and I keep quiet. In the third one the second sign-in arrives with no coordinates, and I say `incomplete`, which is my word for "don't ask me".

I'm proud of that third answer. A sloppier rule would crash and take the whole batch down with it, or read the blank as zero and decide the user was bobbing about in the Gulf of Guinea, where zero meets zero.

## The week my queue went quiet

One day the team replaced the parser. That's the thing upstream of me that reads the vendor's JSON and turns it into my four numbers. They reran my three tests, I passed all three, and it went live.

Then my queue went quiet, and everybody was pleased with me.

I'd have told them not to be, if anyone had asked. My three tests put the numbers straight into my hands, so they start at exactly the point where the parser has already finished. They'd pass if the parser were on fire. And from where I sit, a day when nobody travels impossibly looks the same as a day when the sign-ins stop reaching me. When a record gets thrown away upstream I don't get a blank. I get nothing, and nothing is also what a good day feels like.

## A better test, which I also pass

Somebody sensible decided to start one step earlier, with the raw JSON. The vendor doesn't promise to send the keys in any order, so the two events have them in different orders on purpose.

```python
import json
from dataclasses import replace
from unittest.mock import patch


def parse_vendor_event(raw: str) -> SignIn:
    event = json.loads(raw)
    location = event.get("location") or {}
    return SignIn(
        account=event["user"],
        timestamp=event["occurred_at"],
        latitude=location.get("latitude"),
        longitude=location.get("longitude"),
    )


def test_adapter():
    first = parse_vendor_event(
        '{"user":"demo-user-17","occurred_at":"2026-11-22T09:12:00Z",'
        '"location":{"longitude":-73.79,"latitude":42.25}}'
    )
    second = parse_vendor_event(
        '{"user":"demo-user-17","occurred_at":"2026-11-22T09:24:00Z",'
        '"location":{"latitude":51.51,"longitude":-0.13}}'
    )
    assert (first.latitude, first.longitude) == (42.25, -73.79)
    assert (second.latitude, second.longitude) == (51.51, -0.13)
    assert evaluate((first, second)) == "alert"
    swapped = tuple(
        replace(event, latitude=event.longitude, longitude=event.latitude)
        for event in (first, second)
    )
    assert evaluate(swapped) == "alert"

    partial = parse_vendor_event(
        '{"user":"demo-user-17","occurred_at":"2026-11-22T09:24:00Z",'
        '"location":{"latitude":51.51}}'
    )
    assert partial.longitude is None
    assert evaluate((first, partial)) == "incomplete"
```

Raw text goes in, and out I come at the other end, shouting. Hudson to London, alert. It looks like the parser is fine.

Now look at the part in the middle called `swapped`. It takes the same two events, puts the latitude where the longitude should be, and hands them to me. It's an easy slip in a parser, because both are plain decimals, and Hudson's longitude of -73.79 is also a perfectly legal latitude.

I said alert.

![World map with two pairs of points: Hudson to London in blue, 5,450 km apart, and the same two sign-ins with swapped coordinates in orange, landing in Antarctica and the Indian Ocean, 8,215 km apart](/content/writeups/alert-rule-regression-tests/figure-swapped-coordinates.webp)
*What I was told, and what I was told after the swap. Coastlines from Natural Earth.*

As far as I knew, `demo-user-17` had signed in from the Antarctic ice and then, twelve minutes later, from the Indian Ocean. I measured 8,215 km, checked that it was more than 500, and gave the right answer about a journey nobody has ever made.

The parser on this page gets it right, and the test did the swapping on purpose. But a parser that made that slip for real would sail through any test that starts from the raw JSON and only asks whether I shouted.

## Then somebody tried Delhi

Being right by accident doesn't sound so bad. An alert is an alert. But Hudson and London are so far apart that nearly any nonsense keeps them over the line. Try me on some other pairs, all twelve minutes apart, with the same swap:

<table>
<thead>
<tr><th>Sign-ins</th><th>Real distance</th><th>What I should say</th><th>Distance after the swap</th><th>What I say</th></tr>
</thead>
<tbody>
<tr><td>Hudson, then London</td><td>5,450 km</td><td>alert</td><td>8,215 km</td><td>alert</td></tr>
<tr><td>Delhi, then Bengaluru</td><td>1,740 km</td><td>alert</td><td>381 km</td><td><strong>no-alert</strong></td></tr>
<tr><td>Oslo, then Stockholm</td><td>416 km</td><td>no-alert</td><td>816 km</td><td><strong>alert</strong></td></tr>
<tr><td>San Francisco, then London</td><td>8,617 km</td><td>alert</td><td>no such place</td><td><strong>incomplete</strong></td></tr>
</tbody>
</table>

(City centres, latitude first: Delhi 28.61, 77.21. Bengaluru 12.97, 77.59. Oslo 59.91, 10.75. Stockholm 59.33, 18.07. San Francisco 37.77, -122.42.)

Somebody has the password of a user in Delhi and signs in from Bengaluru, and I sit there and say nothing, because to me both of them are out in the Arctic near Svalbard, a short hop apart. That's another way to get a quiet week, and this time nothing was thrown away. Both sign-ins reached me, and I looked straight at them. Two honest colleagues in Oslo and Stockholm sharing an account get woken up for it. And everyone in San Francisco falls off the planet, since there's no such thing as a latitude of -122.

One bug, and it makes me miss things, cry wolf and shrug, depending on where you live. The only long trip in my test suite was one where it doesn't show.

What catches it is two dull lines back in `test_adapter`. One says the first sign-in has to come out as `(42.25, -73.79)`, in that order, and the other says the same for London. They get checked before I'm even asked. Test what I'm told, and then test what I say about it. If you only have room for one more pair, make it Delhi and Bengaluru, and send it in as raw JSON. Put the numbers straight into my hands and I'll say alert whatever the parser is doing.

## Where exactly I stop caring

The last thing they checked was my edges, which nobody had ever asked me about.

```python
def test_boundaries():
    first = SignIn("demo-user-17", "2026-11-22T09:12:00Z", 42.25, -73.79)
    at_limit = SignIn("demo-user-17", "2026-11-22T09:42:00Z", 51.51, -0.13)
    late = replace(at_limit, timestamp="2026-11-22T09:42:01Z")
    assert evaluate((first, at_limit)) == "alert"
    assert evaluate((first, late)) == "no-alert"
    assert evaluate((at_limit, first)) == "incomplete"

    with patch.dict(evaluate.__globals__, asin=lambda _: 500.0 / 12742):
        assert evaluate((first, at_limit)) == "no-alert"
    with patch.dict(evaluate.__globals__, asin=lambda _: 500.01 / 12742):
        assert evaluate((first, at_limit)) == "alert"
```

Exactly thirty minutes still counts. One second more and I've lost interest. Hand me the pair in the wrong order and I say `incomplete`, because putting them in order is the caller's job, and events do turn up late.

The distance check cheats, and I like how. Finding two towns precisely 500 km apart would be a test of rounding errors and of how big you think the Earth is. So the test swaps out one bit of trigonometry and tells me the answer is 500.0, and I stay quiet. Then it tells me 500.01, and I shout.

## Count the ones I never met

I can be tested to death and still be useless if nobody checks what reaches me, and most of that counting has to happen upstream, before anyone calls me. How many records did the parser accept, and how many did it reject? How many had no coordinates, and from which source? How many pairs came to me and got `incomplete`? Give each of those a clear "out of how many", because two raw records make at most one pair here, and a busy system may use one event in several. Keep the event IDs in the logs and out of the metric labels. Then feed the parser one broken line on purpose and check that the rejected count goes up. The little parser above just throws an error, and I'd never hear about it.

I'm still a simple rule. A VPN exit that moves will fool me, and so will a location database that's wrong. If I do go off, [From Alert to Timeline](/writeups/from-alert-to-timeline) is about what to do next, and [NIST SP 800-61](https://csrc.nist.gov/pubs/sp/800/61/r3/final) covers the bigger picture. Run my tests again whenever somebody touches the parser, the schema or my thresholds.

My queue is quiet again this morning. It might be a good day. I'd be the last to know.
