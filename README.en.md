# genealogia-portuguesa

An agent skill for Claude (and other AI agents) that helps research ancestors in Portuguese records: mainland Portugal, Madeira and the Azores.

*Versão portuguesa: [README.md](README.md)* · MIT licence · [Changelog](CHANGELOG.md)

**Tell Claude your grandparents' names and where they came from. It helps you find the records, read them and avoid linking the wrong person.**

![A 40 second demo with an invented family (captions in Portuguese)](docs/demo.gif)

## Try it without installing anything

Open a chat in Claude or ChatGPT and paste this:

```
I want to find my Portuguese ancestors. Open and follow this method:
https://raw.githubusercontent.com/sipearba-byte/genealogia-portuguesa/main/genealogia-portuguesa/SKILL.md
If you can't open the link, tell me. Don't make anything up and ask me one question at a time.
```

If the assistant can't open the link, open it yourself, copy the text and paste it into the chat. Without installing you get the method; the programs (interactive tree, book, fan chart) and the detailed references come with the installation.

## Why I made it

I started rebuilding my Madeiran family tree and found that the hard part isn't finding the parish book. It's reading it (16th-19th century handwriting, abbreviations, error-prone automatic transcriptions) and not linking the wrong person (namesakes, shifting surnames, the sibling who inherits the name of a child who died).

After several weeks with Claude's help the tree had more than 700 ancestors, some back to the 16th century. Today it is over 2,000, many still to be proven. This skill collects the method that worked and the mistakes that cost me the most time, so the next person doesn't repeat them.

## What it does

- Says where the books are for each parish (tombo.pt, DigitArq, ABM in Madeira, the Azores, FamilySearch) and where to start in each district.
- Teaches how to use FamilySearch full-text search: place filters, period formulas, control searches, and why a search can return zero without meaning the record doesn't exist.
- Offers a protocol for reading records with AI: faithful transcription, a blind second reading by another model, review of names and dates.
- Gives every link a proof grade (seen in the original, index only, probable, hypothesis, doubtful, refuted); three copies of the same record count once.
- Has a list of real pitfalls and a guide for when online records run out (reading rooms, dispensations, wills, inventories).
- Includes a Madeira 1500-1700 guide and a DNA guide for endogamous families.
- Ships dependency-free Python scripts: tree audit, GEDCOM export and an interactive HTML tree showing ancestors top-down (you at the top, then parents, grandparents…) with a detail panel when you click a person.
- Helps tell the story: fun facts, progress by generation and the family history in chapters.

The skill itself is written in European Portuguese, since the records are in Portuguese. Claude will still reply in English if you write in English.

## Install

**Claude app (desktop or web)**
1. Open **Customize → Plugins → Add → Add marketplace**.
2. Enter `sipearba-byte/genealogia-portuguesa`.
3. Install **genealogia-portuguesa**.
4. For automatic updates: **Add → Manage marketplaces → ··· → Sync automatically**.

**Claude Code**
```
/plugin marketplace add sipearba-byte/genealogia-portuguesa
/plugin install genealogia-portuguesa@genealogia-portuguesa
```
Auto-update is off by default. Turn it on in `/plugin` → **Marketplaces** → genealogia-portuguesa → **Enable auto-update**. To update by hand: `/plugin marketplace update genealogia-portuguesa`.

**Other agents:** `npx skills add sipearba-byte/genealogia-portuguesa`, or copy the `genealogia-portuguesa/` folder into your agent's skills folder.

## FAQ

**Do I need to pay?** Pasting the prompt above installs nothing. We have not tested free accounts; if yours has short limits, ask for one person or one record at a time.

**Does it work in ChatGPT or Gemini?** Partly. See what we tested below.

**The AI only asks questions, or tells me to search.** Give it one name and one place and ask it to show you what exists. If it cannot open the archive, open the image yourself and send one record at a time, zoomed to fill the screen.

**I find nothing.** Not everything is online, some books are lost and names are spelled many ways. An empty search does not prove the person was never there.

**I live outside Portugal.** It covers the Portuguese side. You first need the parish of origin. It does not cover archives in other countries.

## ChatGPT and Gemini

It also works outside Claude, with differences. Download the repository (**Code → Download ZIP**) and compress the folder below into a zip of its own.

- **ChatGPT:** compress `genealogia-portuguesa/` and upload it in **Skills → Add → upload**.
- **Gemini:** compress `diretorio/skills/genealogia-portuguesa/` (text only, since Gemini did not load the version with scripts) and upload it in **Skills → Create → Upload**.

What we saw on 1 January 2027, one test on each, on paid plans (yours may differ):

| | ChatGPT | Gemini |
|---|---|---|
| Loads the skill | yes | text version only |
| Follows the proof grades | yes | yes |
| Runs the scripts (audit, tree, fan chart, book) | yes | no |
| Opens archives and reads images | yes, in its own browser | no |
| GEDCOM | yes | yes, written in the chat |

On ChatGPT, one document per archive: it read images at the Madeira archive, Cultura Açores (weak reading) and DigitArq (through tombo.pt). FamilySearch stopped at a captcha and a book at the Porto archive refused for too many requests. We did not check those transcriptions: treat them as a first reading and confirm on the image.

## Example

To see what to expect at the end of the research (or midway), there is an **invented family** of 254 ancestors across 9 generations, built by hand for this repository. Nobody in it is real.

- Open [`exemplo/familia-inventada.html`](exemplo/familia-inventada.html) in a browser (single file, works offline). It opens with the person, parents and grandparents; click "+" to open more, or use "Só o lado da mãe" (mother's side only) to see one branch at a time.
- Each person has a card with dates, where they lived, occupation, sources and how well the claim is proven.
- It also shows repeated ancestors (cousin marriages) and where a line stops and why.

![One branch only](exemplo/img/3-so-um-ramo.png)

Your own tree stays in a folder of yours, outside this repository: `python3 genealogia-portuguesa/scripts/gerar_arvore_html.py tree.json tree.html --raiz <id>`.

## Scripts

```bash
python genealogia-portuguesa/scripts/auditoria_arvore.py my-tree.json
python genealogia-portuguesa/scripts/elos_fracos.py my-tree.json --raiz <id>   # which links to prove first
python genealogia-portuguesa/scripts/json_para_gedcom.py my-tree.json tree.ged
python genealogia-portuguesa/scripts/gerar_arvore_html.py my-tree.json tree.html --raiz <id>
```

By default the GEDCOM and the page leave out anyone who may be alive (`--incluir-vivos` turns this off, for private use). Try them on the invented family in `exemplo/`, which has deliberate errors for the audit to catch.

## How it was made and what is missing

I wrote it with help from Claude (Anthropic) from a real case and tested it with 16 cases in Portuguese (two more, about how the conversation opens and about sources for getting to know each person, have not been run yet). Some parts are unverified (legal access periods, many archive rules); those are marked in the files. If you find a mistake, open an issue.

## Privacy and ethics

Don't publish living people. Don't mass-republish archive or FamilySearch images, and respect each site's terms (don't automate collection). Records reveal foundlings, illegitimacy, slavery and poverty: handle them with care. This is not legal advice; for citizenship, only official certificates count.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: a lesson enters once it has been confirmed in more than one case, and never with real family names.

## License

MIT.
