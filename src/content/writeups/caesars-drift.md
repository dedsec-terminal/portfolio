---
title: "Caesar's Drift"
slug: "caesars-drift"
date: "2026-11-10"
description: "One line of shifted letters, and you already know the first four. Crack it, then see what Caesar and his heir did with the same trick."
category: "crypto"
difficulty: "easy"
tags:
  - classical-cipher
  - known-plaintext
  - ctf
published: true
---

A beacon that doesn't exist sends one line:

```text
MSHN{yvahapvuz_ylclhs_aol_zpnuhs}
```

This is a practice puzzle, so you get two hints. Every letter has been pushed forward through the alphabet by the same number of places, and underneath it all the message looks like `FLAG{...}`. Have a go before you scroll. The first four letters are all you need.

## Four letters give it away

`F` turned into `M`, and that's seven places. One letter only gives you a guess, though, so make the guess predict something. If the shift is seven, `L` has to become `S`, `A` has to become `H` and `G` has to become `N`.

```text
F -> M   +7   the guess
L -> S   +7   predicted, and there it is
A -> H   +7   and again
G -> N   +7   and again
```

It's easy to walk the wrong way from here. Seven is how far the beacon pushed the letters, so you have to pull them back. Push `MSHN` seven more and you get `TZOU`, which is no use to anyone.

## Caesar used three

The Roman writer Suetonius says Julius Caesar did this with his private letters. To read one, he explains, you swap [the fourth letter of the alphabet for the first](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Suetonius/12Caesars/Julius%2A.html#56), so D becomes A, and so on through the rest.

That's our beacon with a smaller number. It also has our beacon's weakness, because a letter is a very predictable thing. If you can guess how it opens, you've got your `FLAG`, and one good guess gives up the whole page.

## Augustus runs out of alphabet

Caesar's heir did it too, and he was lazier about it. Suetonius says Augustus moved everything along by one, B for A and C for B. Then he adds a detail I like more than the cipher itself: [*pro X autem duplex A*](https://penelope.uchicago.edu/Thayer/L/Roman/Texts/Suetonius/12Caesars/Augustus%2A.html#88). For X, he wrote AA.

X was the last letter of the alphabet he was using. ([One old English translation](https://www.gutenberg.org/ebooks/6400) says Z, to be helpful.) He got to the end, had nowhere to go, and instead of circling back to the start he just wrote the first letter twice.

Two thousand years later that's still the place where a homemade decoder breaks. Take the body of our message and pull the letters back by seven. `y` gives `r` and `v` gives `o`, with no trouble. The third letter is `a`, and there's nothing seven places before `a`. Augustus would have had to invent something. We go round the back: `(0 - 7) % 26` is 19, and 19 is `t`.

`r`, `o`, `t`. Keep going and the first word comes out as `rotations`, from a part of the message that never helped us pick the seven.

## The machine does it properly

```python
from string import ascii_lowercase, ascii_uppercase

def shift_letters(text, places):
    places %= 26
    alphabet = ascii_uppercase + ascii_lowercase
    upper = ascii_uppercase[places:] + ascii_uppercase[:places]
    lower = ascii_lowercase[places:] + ascii_lowercase[:places]
    return text.translate(str.maketrans(alphabet, upper + lower))


message = "MSHN{yvahapvuz_ylclhs_aol_zpnuhs}"
shift = (ord("M") - ord("F")) % 26
assert shift_letters("FLAG", shift) == "MSHN"
assert shift_letters("Aa_Zz!", shift) == "Hh_Gg!"

flag = shift_letters(message, -shift)
assert flag.startswith("FLAG{") and flag.endswith("}")
assert shift_letters(flag, shift) == message
print(flag)
```

```text
FLAG{rotations_reveal_the_signal}
```

The odd little `Aa_Zz!` line is there for Augustus. It checks that `Z` goes round to `G`, that small letters stay small, and that the punctuation doesn't move.

The last check encodes the answer again and compares it with the original. It's worth having and it proves less than it seems to, because it would pass for any shift at all, as long as you undo the same one you did. It tells you nothing got lost on the way there and back. What tells you the answer is seven is that you can read it.

## The note in his other hand

On the morning of 15 March, 44 BC, Caesar was on his way to the Senate when somebody pushed a paper into his hand. It described the plot to kill him. As far as Suetonius says it wasn't in cipher or hidden in any way. Caesar put it with the other papers he was holding in his left hand, [meaning to read it later](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Suetonius/12Caesars/Julius%2A.html#81).

![Jean-Léon Gérôme's painting of the Senate after the murder: Caesar's body lies in shadow at the front left, his killers crowd towards the light with their swords raised, and rolled papers lie on a bench to the right](/content/writeups/caesars-drift/death-of-caesar-gerome.webp)
*Jean-Léon Gérôme, The Death of Caesar (finished 1867). Public domain, Walters Art Museum, via Wikimedia Commons.*

It takes a moment to find him in Gérôme's painting. He's the heap of cloth in the bottom corner. Over on the right there are rolled papers lying on a bench, and I can't look at them without wondering which one it was.

He's the man we named the cipher after. The message that mattered most to him came in plain text, and he was already holding it.
