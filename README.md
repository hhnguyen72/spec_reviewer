# Spec Reviewer

**Find the holes in your plan before you build it.** Three AI reviewers read a software spec and ask about what's missing. A person decides every finding.

![A spec line, the question Spec Reviewer asks about it, and why it matters](pictures/finding.png)

[Try the demo](https://claude.ai/artifact/5b785jFipvtkfZRmvKbdeQ) · No setup. It uses an invented spec and example findings.

> **Status (18 Dec 2026): in progress, prototype.** It runs on your own computer and isn't deployed. 5 of 6 slices are merged. Slice 6, scoring against labeled cases, has not started.

## How it works

1. **You give it a spec** as a plain text file.
2. **Three reviewers look for gaps.** The PM looks for missing decisions, the Tester asks if it can be tested, and Security asks who could misuse it.
3. **Code checks every quote.** A finding that doesn't quote the spec word for word is rejected.
4. **You accept or reject each finding** and give a reason. The AI never rewrites your spec.

![The demo's review page: the spec on the left and the findings on the right, most important first](pictures/review.png)

*Pictures are from the demo. Its design is newer than the page this code makes today.*

## Does it work?

**Not proven yet.** On one invented spec it tied with plain Claude: 4 useful gaps each, with a longer list to read. It has not been shown to beat a single prompt. A fairer test, on labeled cases, comes next.

## Run it

You need Python 3 and [Claude Code](https://code.claude.com/docs), signed in. It uses your Claude plan. Don't give it work or military data.

    python src/review.py spec.txt

It saves the review and prints the command that opens it as a page. To decide each finding in the browser:

    python src/decide.py spec.txt path/to/review.json

## Tests

173 pass on recorded or synthetic data, with no live Claude calls:

    python -m pytest -q --ignore=tests/test_scorer.py

The scorer isn't in this repo yet.

## How it was made

I set the scope, the rules and the tests it has to pass, and I approve every change. Claude Code writes the code. The reasoning is in [docs](docs), including the [vision](docs/00-vision.md), the [risks](docs/02-risks.md) and the [first comparison with plain Claude](docs/decisions/checkpoint-1-plain-claude.md).

Personal project. Not affiliated with Anthropic.
