# bleed

[![BloodPkg](https://bloodpkg.org/badge/thibaultjaigu/bleed.svg)](https://bloodpkg.org/pkg/thibaultjaigu/bleed/)

**See where your coding agent bleeds tokens.**

One command reads your Claude Code transcripts and opens a flamegraph of what every file, command and tool really cost you. It runs offline, needs no API key, and is one 1.2 MB file written in [Blood](https://blood-lang.org).

![A bleed report made from demo data](docs/report.png)

```sh
curl -fsSL https://raw.githubusercontent.com/Thibaultjaigu/bleed/main/install.sh | sh
bleed
```

The prebuilt binary is for macOS on Apple silicon. On Linux, [build it](#build-it) for now.

## Why

Usage counters tell you *how much* you spent. `bleed` tells you *on what*.

Everything Claude reads stays in the context window and is sent again with every call after it. A 28k-token `package-lock.json` costs 14 cents to read once on Opus 5.6. Carry it through 194 calls and it costs about $1.22, or $2.00 if the cache expires a few times on the way. No counter shows you that line.

`bleed` does, along with:

- **Re-sent context**: how much of your spend went on things Claude had already seen
- **Cache rebuilds**: what you paid when the prompt cache expired and old context was written again
- **Re-reads**: files read again while they were still in context
- **Overhead**: the system prompt, tool definitions and memory files that ride along on every call
- **Subagents**: what they cost, and on what

## Show off the damage

**Save share card** in the report makes a picture with categories only. No file, project or session names.

![A share card made from demo data](docs/card.png)

## Options

```
bleed                  everything in ~/.claude/projects
bleed --days 7         the last week
bleed path/to/logs     another folder
bleed --json           raw numbers
bleed --no-open -o report.html
```

## How it works

Every API call in a transcript records its exact token counts. The growth of the prompt from one call to the next is therefore exactly what the items added in between weigh, so `bleed` needs no tokenizer. It replays each session, keeps track of what is in the window, and charges each item its share of every call that carried it. Compaction empties the window.

**Exact:** tokens, calls and total cost. Repeated log lines for one streamed reply are counted once.

**Estimated:** the split. Items added in the same step share that step's growth by size. Growth the log can't explain is filed under "System prompt & tools".

Costs use [Anthropic's list prices](https://platform.claude.com/docs/en/about-claude/pricing) as of 27 December 2026. On a Pro or Max plan, read them as "what this would have cost through the API". Fast mode, batch and regional pricing aren't modelled, and models without a known price count as $0 and are reported.

## Speed

3 GB of transcripts (124 files) take about 0.1 s on an M3 Max once the files are in the disk cache, and about 1 s the first time. Files are memory-mapped and replayed in parallel, and the JSON is walked in place without building a tree.

## Privacy

`bleed` makes no network requests. The report is a local HTML file at `~/.bleed/report.html`. It contains file paths, command names, URL hosts, subagent descriptions and session titles, but no prompts, file contents or replies. Read it before you send it to anyone, or use the share card.

## Build it

Needs [Blood 0.0.25](https://github.com/anomalyco/blood#get-started) and Clang 16 or newer.

```sh
git clone https://github.com/Thibaultjaigu/bleed && cd bleed
mkdir -p build && blood build bleed.main -o build/bleed
python3 demo/make.py && ./build/bleed demo/logs   # try it on invented data
```

The report lives in `web/report.html`. Run `web/embed.sh` after you change it.

Blood is in early pre-alpha, and so is this. Codex support is next. Issues and pull requests are welcome.

MIT
