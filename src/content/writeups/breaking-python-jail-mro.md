---
title: "The Warden Who Took Away the Doors"
slug: "breaking-python-jail-mro"
date: "2026-11-12"
description: "A walk round a restricted Python eval with the warden who built it, to find out what's really keeping the prisoners in."
category: "misc"
difficulty: "medium"
tags:
  - python-sandbox
  - jailbreak
  - mro-traversal
  - pwn
  - ctf
published: true
---

Every restricted `eval` has a warden. It's whoever wrote it, and on the day they wrote it they were sure.

This one guards a small program that takes a line of text from a stranger and evaluates it as Python. The warden is pleased to show us round.

```python
restricted_env = {"__builtins__": None}
blocked = ["import", "os", "sys", "eval", "exec", "open", "read", "system", "_"]
expression = input().strip()
if any(token in expression for token in blocked):
    raise ValueError("Rejected: forbidden token detected.")
eval(expression, restricted_env)
```

"I took away the doors," the warden says, pointing at `{"__builtins__": None}`. No `open`, no `print`, nothing to call. "And there's a man at the gate with a list of words he won't let through."

![Classic Rollsafe meme: Cannot import os if you delete builtins](/content/writeups/breaking-python-jail-mro/meme-sandbox.webp)

It does look shut. Let's walk round it.

## First lap: the missing doors

Taking away the builtins takes away names. Nobody in here can say `open`, because this room has never been told what `open` means.

Python isn't held together by names, though. Everything in it is an object. Every object knows its class, every class knows its parents, and if you follow the parents up you always arrive at `object`, which can [list its children](https://docs.python.org/3/reference/datamodel.html). Even an empty pair of brackets has that family tree behind it.

So a prisoner with nothing but punctuation is still related to everybody in the building. The warden has taken out the doors and left the corridors.

## Second lap: the man at the gate

Then what's keeping anyone in?

Look down the list of words. `import`, `os`, `eval` and the rest are the ones that make a reader nod. The one doing the work is the last one, a single underscore. Python spells all of those family lookups with underscores, so if you can't type one, the obvious first step up the tree is gone.

That's a lot to hang on one character, and it's the one somebody is going to remove. Sooner or later this program gets a variable called `total_price`, the man at the gate turns it away, a ticket says the filter is too strict, and out comes the underscore. Every scary word is still banned, so it feels like a small change.

Here's what that small change lets through, on Python 3.14, with the builtins still gone and every other word still on the list:

```python
[c for c in ().__class__.__base__.__subclasses__() if c.__name__ == "BuiltinImporter"][0]().load_module("o" + "s").name
# Returns: 'nt' (or 'posix') with __builtins__ = None
```

The man at the gate reads carefully and never sees a word he knows. The only forbidden one is in two halves when it passes him, and it gets joined up inside.

I should be fair to the warden. The jail as it was written, underscore and all, I haven't got out of. The obvious idea is to make an underscore once you're inside, but the tool you'd reach for, `bytes`, was one of the doors. And a piece of text with an underscore in it still isn't a lookup unless something in the room will do the looking up for you. So I have no escape to show you. That tells you something about me, and very little about the jail.

## Third lap: look at the walls

![Vincent van Gogh's painting of prisoners walking in a tight circle at the bottom of a prison yard, with brick walls rising out of the top of the picture and three men standing at the right](/content/writeups/breaking-python-jail-mro/prison-courtyard-van-gogh.webp)
*Vincent van Gogh, The Prison Courtyard (1890), painted from an engraving by Gustave Doré. Public domain, via Wikimedia Commons.*

This one is a proper prison yard. There's a floor, there are walls, and you can't see the top of them. Nobody had to make a list of the ways out, because it was built as a yard.

Python was built to be lived in. It's got doors and corridors everywhere on purpose. Our warden has nailed up a few of them and hung a sign outside that says prison.

You can keep nailing things up. People have been trying since long before this, and Ned Batchelder's [Eval really is dangerous](https://nedbatchelder.com/blog/201206/eval_really_is_dangerous.html) from 2012 is a good tour of how it goes.

## A smaller room

Or you can ask what the strangers came here to do. If the answer is sums, build a room that only does sums.

```python
import ast
import operator

OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.USub: operator.neg,
}


def calc(text: str) -> float:
    if len(text) > 200:
        raise ValueError("too long")
    return walk(ast.parse(text, mode="eval").body)


def walk(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](walk(node.left), walk(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](walk(node.operand))
    raise ValueError(f"not allowed: {type(node).__name__}")
```

There's no `eval` in there at all. Python's own parser turns the text into a tree, and `walk` goes through it one piece at a time. It knows numbers, four operations and a minus sign. Hand it anything else and it stops.

```text
2 + 2              4
-(3 - 10) * 1.5    10.5
(1).__class__      ValueError: not allowed: Attribute
9 ** 9 ** 9        ValueError: not allowed: BinOp
'a' * 9            ValueError: not allowed: Constant
len                ValueError: not allowed: Name
```

Look for the rule against attributes and you won't find one. Nobody had to think of it. There just isn't a rule that lets them in, and the same goes for everything I've forgotten to worry about. Powers are missing on purpose, because `9 ** 9 ** 9` is a perfectly polite way to hang a server. If you need them, put a ceiling on both numbers.

Two things are still on you. Dividing by zero raises the usual error, and text that isn't Python at all raises a `SyntaxError` from the parser, so catch both. And keep the length limit, because the [parser's own documentation](https://docs.python.org/3/library/ast.html) warns that a big enough or tangled enough input can crash the interpreter before `walk` ever sees it.

If the strangers really do need to run Python, then let them, and put the walls outside Python: a separate process with no network, no secrets and strict limits, in something you can throw away.

The warden looks round the smaller room and asks where to hang the list of words. You don't need one in here. It's the first thing all day that's made them look unsure.
