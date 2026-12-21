# STE80 Humanizer

[![skills.sh installs](https://skills.sh/b/Dodaios/ste80-humanizer)](https://skills.sh/Dodaios/ste80-humanizer) [![validate](https://github.com/Dodaios/ste80-humanizer/actions/workflows/validate.yml/badge.svg)](https://github.com/Dodaios/ste80-humanizer/actions/workflows/validate.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

<a href="https://trendshift.io/repositories/346973?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-346973" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/346973/daily?language=Python" alt="Dodaios%2Fste80-humanizer | Trendshift" width="250" height="55"/></a>

Built by the team behind [Dodaios](https://github.com/Dodaios/Dodaios), the open-source assistant that runs your coding agents for you.

STE80 Humanizer makes AI-written text read like a careful person wrote it, without changing what it says. It combines two methods:

1. **The humanizer method.** Remove the 26 tells from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), in the catalog of [blader/humanizer](https://github.com/blader/humanizer).
2. **Karpathy's STE80 method.** Rebuild the sentences to be "80% of the way to ASD-STE100", the controlled English of aircraft maintenance manuals.

**Before**

> Great question! In this Kubernetes deployment, the container is automatically restarted by the kubelet after 3 consecutive liveness probe failures — a limit set by `failureThreshold`. However, it's important to note that if `initialDelaySeconds` is too short, the kubelet could potentially restart the container before the app finishes startup.
>
> That's the real takeaway.

**After**

> In this Kubernetes deployment, the kubelet restarts the container after 3 liveness probe failures in a row. The `failureThreshold` field sets this limit.
>
> If `initialDelaySeconds` is too short, the kubelet can restart the container before the app finishes startup.

The goal is text that people read easily. Getting past AI detectors is not a goal.

## Why two passes

Deleting "Great question!" leaves a long, passive sentence. The [worked example](references/worked-example.md) shows how the two passes change it.

| Step | What is left |
|---|---|
| Original | Chatbot greeting, dash, "however", "could potentially", dramatic closer |
| After Pass 1 | The filler is gone. The first sentence still says "the container is automatically restarted by the kubelet". |
| After Pass 2 | The kubelet acts. A separate sentence names the field that sets the limit. The risk of an early restart remains a possibility. |

## The method: what Karpathy said

On 2 October 2026, [Andrej Karpathy posted](https://x.com/karpathy/status/2105819303471976479) tips for one problem: as LLMs do more of the work, people spend more time reading and understanding what the models produce. His first tip:

> Ask your LLM to explain something in ASD-STE100, it's a controlled language specification originally developed for aerospace maintenance documentation. LLMs well-versed in this language and it comes with heavy constraints on clean writing style that I often find a lot more readable. Sometimes I've tried to soften it a bit e.g. ask for "80% of the way to ASD-STE100" because the spec is quite stringent.

The post then goes up a ladder: diagrams, then HTML pages, then explainer videos. His conclusion is that our work moves "up the abstractions into oversight and understanding". Clear output is the bottleneck, and writing is the first step.

[![Simplified Technical English: overview. Document structure, anatomy of STE sentences, verb forms, dictionary entries, writing rule limits and history.](assets/ste100-overview.png)](assets/ste100-overview.png)

*The STE overview graphic from [Karpathy's post](https://x.com/karpathy/status/2105819303471976479). Click to enlarge. Note: a later fact check found errors in the dictionary panel (D). In ASD-STE100 Issue 9, "approximately" is approved, "TEST" is approved only as a noun (not as a verb), and there is no entry for "in order to". This skill follows Issue 9.*

**ASD-STE100** (Simplified Technical English) is from the 1980s aerospace industry. It was made for mechanics whose first language is not English, because a misread step on an aircraft can kill. Its rules:

- 20 words per instruction and 25 per description
- one instruction per sentence
- active voice and simple tenses
- one meaning per word, with about 900 approved words
- one topic per paragraph, and six sentences at most

**Why "80%"?** At 100%, "check" and "test" are nouns only. "May" and "should" are banned, and many common words are not allowed. Normal prose sounds stiff. At 80%, you keep the full structure and only as much vocabulary as still sounds natural:

| STE rule | 100% (Strict mode) | 80% (default) |
|---|---|---|
| Sentence length 20 / 25 | Hard limit | A few words over is fine |
| One idea per sentence | Always | Always |
| Active voice, simple tenses | Always | Always |
| Approved dictionary only | Yes | No, use the plain common word |
| "check", "test" as verbs | No | Yes |
| "may", "should" | No | Yes, for real uncertainty |
| Contractions | No | Yes, in casual text |
| Semicolons | No | No |

Karpathy's tip is about readability. It does not remove chatbot phrases, so Pass 1 does that first.

## How to read the skill

[SKILL.md](SKILL.md) has two numbered lists:

- **§1 to §26:** the AI tells (Pass 1).
- **S1 to S15:** the STE80 structure rules (Pass 2).

Both lists are compact tables with a short example. Pass 2 says what changes between **80%** and **Strict**. The full entries, with **Watch for**, **Problem**, **Before** and **After**, are in [references/ai-tells.md](references/ai-tells.md) and [references/ste80-rules.md](references/ste80-rules.md). *Weak alone* means: act only if other tells are near. The skill reports its edits by number, for example "§1, §8, S2", so you can look each one up.

## Installation

Once installed, the skill answers to `/ste80-humanizer`. It also starts by itself when you ask to humanize, simplify or de-AI a text, or ask for STE.

### Any agent (skills.sh)

```bash
npx skills add Dodaios/ste80-humanizer
```

Global install for one agent, or for all of them:

```bash
npx skills add Dodaios/ste80-humanizer --global --agent claude-code
npx skills add Dodaios/ste80-humanizer --global --agent codex
npx skills add Dodaios/ste80-humanizer --global --agent cursor
npx skills add Dodaios/ste80-humanizer --global --agent '*'
```

Without `--global`, the skill goes into the current project only. The [skills CLI](https://github.com/vercel-labs/skills) from Vercel works with Claude Code, Codex, Cursor, OpenCode and many more agents.

### Claude Code plugin

```
/plugin marketplace add Dodaios/ste80-humanizer
/plugin install ste80-humanizer@ste80-humanizer
```

### Claude.ai and Claude Desktop

Download the skill ZIP from the [latest release](https://github.com/Dodaios/ste80-humanizer/releases/latest). Upload it in Settings → Capabilities → Skills.

## Usage

```
/ste80-humanizer
<paste text>
```

Or just ask:

```
This sounds like ChatGPT wrote it. Make it sound like a person.
Rewrite this README 80% of the way to ASD-STE100.
Explain how TLS handshakes work in STE.
Light touch: just remove the AI stuff from docs/intro.md.
Convert docs/runbook.md to strict STE.
Does this email sound like AI? Just tell me, don't rewrite it.
```

| Mode | When | What it does |
|---|---|---|
| **Humanize (default)** | Normal requests | Pass 1 fully, Pass 2 at 80%. Keeps your voice. |
| **Light** | "light touch", "just remove the AI stuff" | Pass 1, plus only the worst sentences from Pass 2. |
| **Strict STE** | "strict", "full STE", procedures, safety notes | Pass 1 and all of Pass 2 at 100%. |

**Match your voice.** Add a sample of your own writing. The skill then matches your sentence length, words and punctuation.

**Check the meaning.** The skill checks each source fact against the rewrite, then looks for support for each new sentence. "40+" stays "40+". An estimate stays an estimate. A recommendation stays optional. Ask for "only the rewrite" to skip the edit report.

## Pass 1: the 26 AI tells

| # | Tell | Before | After |
|---|---|---|---|
| **A. Staging instead of stating** ||||
| 1 | **Not X but Y** | The build tool doesn't just cache each step. It also skips steps whose inputs have not changed. | The build tool caches each step and skips steps whose inputs have not changed. |
| 2 | **One-line closers** | Latency dropped to 40 ms. That's the real win. | Latency dropped to 40 ms. |
| 3 | **Sayings that sound deep** | At its core, trust is a shared dashboard. Both teams see the same data. | Both teams see the same data. |
| 4 | **Staged run-up** | Let's dive in. The API allows 100 requests per minute. | The API allows 100 requests per minute. |
| 5 | **Arguing with no one** | To be clear, I'm not against microservices. We split the billing service first. | We split the billing service first. |
| **B. Rhythm by rule** ||||
| 6 | **Forced triads** | The dashboard lists open alerts for review, inspection, and examination. | The dashboard lists open alerts for review. |
| 7 | **Repeated openings** (*weak alone*) | It reads the config. It checks the schema. It starts the server. | It reads the config and checks the schema. Then it starts the server. |
| 8 | **Dashes everywhere** | The migration — which took six weeks — is done. | The migration took six weeks and is done. |
| 9 | **Stacked qualifiers** (*weak alone*) | This could potentially cause errors. | This can cause errors. |
| 10 | **Hyphenated pairs** (*weak alone*) | The API is well-documented. | The API is well documented. |
| 11 | **Passive, missing subjects** (*weak alone*) | No account needed. | You do not need an account. |
| **C. Inflation and borrowed authority** ||||
| 12 | **Overused AI words** | The SDK leverages a robust cache for API responses on the device. | The SDK caches API responses on the device. |
| 13 | **Inflated significance** | Version 2.0 adds a CLI and drops support for Node 16, marking a pivotal moment in the project's journey. | Version 2.0 adds a CLI and drops support for Node 16. |
| 14 | **Vague association** | The report says the outage was linked to the DNS change. | The report links the outage to the DNS change. |
| 15 | **Shallow -ing riders** | ..., highlighting its commitment to accessibility | (cut) |
| 16 | **Sales language** | Our groundbreaking editor runs in VS Code. | The editor runs in VS Code. |
| 17 | **Borrowed authority** | Experts agree, the maintainers say in their notes, that Rust will shape the field. | The maintainers say in their notes that experts expect Rust to shape the field. |
| 18 | **Avoiding is / has** | The settings page serves as the central hub and boasts 40 options. | The main settings page has 40 options. |
| **D. Formatting by rule** ||||
| 19 | **Bold as decoration** | **Performance:** Pages now load faster. | Pages now load faster. |
| 20 | **Decorative headings** | ## 🚀 Installing The CLI → | ## Install the CLI |
| 21 | **Curly quotes** (*weak alone*) | “true” | "true" |
| **E. Leftovers from the chat and the draft** ||||
| 22 | **Chatbot residue** | Great question! ... I hope this helps! | (cut the wrapper) |
| 23 | **Knowledge-limit hedges** | As of my last update, the library likely dates to around 2015. | The library likely dates to around 2015. |
| 24 | **Heading repeated** | ## Security / Security is important. | (cut the line) |
| 25 | **Writing about the document** | This section explains how the function looks up users in a hash map. | The function looks up users in a hash map. |
| **F. Writing for the wrong reader** ||||
| 26 | **Re-explaining what the reader knows** | As you said, the job fails on the first of the month. I think we should switch to UTC. | I recommend that we switch to UTC. |

## Pass 2: the 15 STE80 rules

| # | Rule | 80% vs Strict |
|---|---|---|
| S1 | One idea per sentence | 80% allows two linked facts with "and" or "because" |
| S2 | Short sentences: 20 words (instructions), 25 (descriptions) | 80% allows a small overrun |
| S3 | Condition first: "If X, do Y." | Same |
| S4 | Do not drop words ("the", "a", "that") | 80% allows fragments in tables and headings |
| S5 | Lists for steps and complex content | Same |
| S6 | Active voice | Same |
| S7 | Simple tenses only | Same |
| S8 | Verbs, not nouns, no "-ing" chains | Strict: "check" and "test" are nouns |
| S9 | Keep the strength of the claim | 80% keeps "may" and "should" for uncertainty or advice. Strict uses "We recommend" for advice. |
| S10 | Plain words, one meaning each, no phrasal verbs | 80% keeps natural words |
| S11 | One term per thing | Same |
| S12 | No noun stacks over three words | Same |
| S13 | One topic per paragraph, six sentences at most | Same |
| S14 | Procedure apart from description, warnings first | Same |
| S15 | Simple punctuation, no semicolons | Strict: also no contractions |

More examples: [references/ste80-rules.md](references/ste80-rules.md). Full strict rules and a checklist: [references/strict-mode.md](references/strict-mode.md). More than 100 plain-word swaps: [references/word-swaps.md](references/word-swaps.md).

## Checker

`scripts/ste_check.py` is a small Python linter with no dependencies. It flags many Pass 1 tells, such as not-X-but-Y, chatbot phrases, run-ups, fake depth, stacked hedges, vague authority and association, "-ing" riders, inflated claims, AI words, hyphen pairs and curly quotes. It also flags the measurable Pass 2 rules: sentence and paragraph length, semicolons, dashes, passive voice, perfect and progressive tenses, "-ing" forms and phrasal verbs.

```bash
python scripts/ste_check.py README.md
python scripts/ste_check.py --strict docs/runbook.md
python scripts/ste_check.py --ignore passive,word docs/guide.md
python scripts/ste_check.py --select not-x-but-y,chatbot docs/guide.md
python scripts/ste_check.py --max-findings 5 docs/guide.md
python scripts/ste_check.py --list-rules
python scripts/ste_check.py --compare draft.md rewritten.md
python scripts/ste_check.py --compare draft.md rewritten.md --check-additions
cat draft.txt | python scripts/ste_check.py -
```

Use UTF-8 for files and pipes. Pass `-` to read one file from standard input.

`--select` runs only the named rules. `--ignore` skips them. `--list-rules` shows all rule names. `--max-findings N` exits with 0 if there are N findings or fewer. Use it to adopt the checker on old docs in CI and lower N over time.

`--compare ORIGINAL REWRITE` looks for numbers, code, CLI flags, link targets, quotes and qualifiers that the rewrite lost. It treats `50 ms` and `50ms` alike. It flags a change from `50 ms` to `50 s` or from "up to 60%" to "60%".

Add `--check-additions` to find new numbers, code, URLs and quotes too. For example, if the rewrite adds "Tests took 20 ms" on line 4, the report marks `rewrite:4`. A replacement can give two findings, one for each file. With this option, `--json` includes a `side` field (`original` or `rewrite`) on each finding.

The checker recognizes fenced and inline code. It also recognizes long flags such as `--dry-run` and identifiers such as `legacy_orders` in plain text. Adding backticks around either one preserves the value.

The checker compares occurrences across each file. It cannot tell who did what, detect every change in certainty or prove that a new claim is true. Read both versions.

To silence findings on an intentional quote or example, add an HTML comment. Without rule names, the comment silences all rules. The checker ignores these comments in code blocks and inline code. An unknown rule name in a comment gives a `directive` finding.

```markdown
<!-- ste-check-disable-next-line passive -->
The token is validated by the gateway.

<!-- ste-check-disable -->
Quoted text that you do not want to edit.
<!-- ste-check-enable -->
```

It is a heuristic, not an AI detector and not a compliance checker.

## Tests

`tests/` has unit tests for the checker. Run them with `python -m unittest discover -s tests`.

`evals/` has five cases for `claude plugin eval`. They cover a README rewrite, a new explanation, a strict runbook, a casual post and an incident report. To run them locally, use `claude plugin eval . --no-publish --allow-tools Write Edit Bash`.

In earlier trials, the base model often got the style right when the prompt named ASD-STE100. In the casual post, it invented a quote and changed "40+ customers" to "40-odd". The run with the skill kept the number. In the README rewrite, it kept "you may need to" and flagged a contradiction. These small tests give examples of what to check in your own text.

## Limits

- **STE is for clear explanatory text.** For fiction, speeches and brand copy, the skill does Pass 1 only.
- **STE is an English standard.** For other languages, the skill applies the tells and the structure rules, but not the English word lists.
- **"STE style" is not "STE compliant."** Compliance needs the official dictionary, trained writers and review.

## Sources and credits

- Andrej Karpathy on X, 2 October 2026: https://x.com/karpathy/status/2105819303471976479
- ASD-STE100 Issue 9 (2025): https://www.asd-ste100.org
- Wikipedia, [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup)
- [blader/humanizer](https://github.com/blader/humanizer) by Siqi Chen (MIT). Pass 1 follows its 26-pattern catalog and order, with new examples. Its license notice is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- Hacker News discussion of STE skills (July 2026): https://news.ycombinator.com/item?id=49114639

## Disclaimer

This skill does not contain the ASD-STE100 specification or its dictionary. The STE rules are paraphrased and simplified. ASD-STE100 and Simplified Technical English are trademarks of ASD (AeroSpace, Security and Defence Industries Association of Europe). This project is not affiliated with or endorsed by ASD.

## License

[MIT](LICENSE)
