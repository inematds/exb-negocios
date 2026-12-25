# The INEMA framework for business — AI in everyday work

[![The INEMA framework for business](guia/assets/banner-en.jpg)](https://inematds.github.io/exb-negocios/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

[exb-pub](https://inematds.github.io/exb-pub/guia/en/) shows the architecture INEMA uses to produce its own projects, with AI as a part you can swap out. This project applies the same framework to seven sectors: retail, education, agriculture, engineering, consulting, real estate, and accounting. Each has a worksheet that explains where the data comes from, what AI prepares, who approves it, and what remains the professional’s responsibility. Retail comes with a kit tested end to end using fictional data. All you need is Claude Code or Codex through your subscription and a file exported from your system.

**What was measured and what is proposed.** INEMA has only measured the framework while producing its own projects (software, kits, courses, and videos). Here, Retail is **TESTED with fictional data** (21/12/2026). The other six worksheets are **PROPOSED**. None of the seven has been validated by an industry professional yet.

**Prompt to paste into your AI (Claude Code or Codex):**

> Read the guide at https://inematds.github.io/exb-negocios/guia/en/ and the repository at https://github.com/inematds/exb-negocios (README, VISAO, and PLAYBOOK).
> Ask me up to five questions about my business: what I do every week, where the data comes from (spreadsheet, system, or paper), who approves the work, and whether customer data is involved.
> Then tell me which of the seven worksheets best matches my situation, what my initial AL3 scope is (terminal + exported file + draft), and what remains my responsibility or that of an industry professional.
> Wait for my approval before installing or changing anything. Avoid reading files containing customer data or sending anything to anyone.

## 📖 User guide

Full guide at **https://inematds.github.io/exb-negocios/guia/en/**

## The three views

| View | Where | What it covers |
|---|---|---|
| **Roadmap** (understand) | [the guide](https://inematds.github.io/exb-negocios/guia/en/) and [VISAO.md](VISAO.md) (in Portuguese) | the case for five changes, what changes across the 8 rules, the seven worksheets, and where to start |
| **Playbook** (build from scratch) | [PLAYBOOK.en.md](PLAYBOOK.en.md) | from an empty folder to the Retail replenishment report, with a reviewer and a weekly routine |
| **Kit** (ready-to-use components) | this repository | `kit/` (worksheets, rules, pseudonymization) and `segmentos/comercio/` (the tested case) |

## The seven worksheets

| # | Sector | Initial scope (AL3) | Status |
|---|---|---|---|
| 1 | Retail | inventory and replenishment based on the point-of-sale CSV | TESTED (fictional data) |
| 2 | Education | announcements to families as a group, with no student data | PROPOSED |
| 3 | Agriculture | weekly report by field based on the spreadsheet | PROPOSED |
| 4 | Engineering | draft daily construction log based on the foreman’s notes | PROPOSED |
| 5 | Consulting | draft assessment using aggregate metrics | PROPOSED |
| 6 | Real estate | draft reply to a lead whose name is replaced with a code | PROPOSED |
| 7 | Accounting | list of missing documents without reading monetary amounts | PROPOSED |

**Where can I download it?** Get it directly from the repository at https://github.com/inematds/exb-negocios. No installer is required.

## How much it costs

The guide and kit are free: R$0 beyond your subscription (verified on December 21, 2026). You need Claude Code or Codex, through your Claude or ChatGPT subscription; check the price on the official website. The kit doesn't use an API key or charge per use.

- **🧠 AI:** Reads your prompt, asks questions, points to the closest summary, follows the recipe, and summarizes the draft. This uses your plan's limit.
- **⚙️ Software, no AI:** The restocking math, the reviewer, swapping personal data for codes, and the Monday routine all run on your computer, without using AI.

## What’s in the kit

This kit helps you use AI to run your business: see what changes, what you’re still responsible for, and how to start with a draft, using retail as the tested example. Here’s what you get:

**The main components**

- **[Seven business profiles (in Portuguese)](VISAO.md)**: show where the data comes from, what the AI prepares, who approves it, and what the law requires a professional to do. Only retail was tested.
- **[Table of the eight rules](kit/fichas.py)**: shows which rules of the INEMA Framework stay the same and which adapt when you apply it to a business.
- **[Ready-to-use prompt for your AI](kit/__main__.py)**: asks the AI to ask you up to five questions, point you to the business profile closest to your situation, and suggest where to start.
- **[Inventory restocking](segmentos/comercio/reposicao.py)**: reads the sales and inventory spreadsheets, lists products below minimum stock, and prepares a draft purchase order for each supplier.
- **[Restocking reviewer](segmentos/comercio/revisor.py)**: checks the draft against the spreadsheets and flags stock, case quantity, or cost errors, missing products, and orders for more perishables than the store can sell before they expire.
- **[Restocking instructions (the skill) (in Portuguese)](segmentos/comercio/.claude/skills/reposicao/SKILL.md)**: guides the AI step by step through checking the files, doing the math, running the reviewer, and giving you a short summary without sending anything.
- **[Replacing personal data with codes](kit/pseudonimiza.py)**: replaces values in the columns you specify with codes and stops if it finds a Brazilian individual or business tax ID (CPF or CNPJ), phone number, or email address in another column. Names in free text pass through.

**What else is included**

- **[Retail playbook](PLAYBOOK.en.md)**: shows you how to set up restocking from an empty folder and verify each step, in Portuguese, English, and Spanish.
- **[Monday routine](segmentos/comercio/rotinas)**: prepares the draft and runs the reviewer every Monday at 7 a.m. once you enable the schedule on Linux.
- **[Fictional test data](segmentos/comercio/dados)**: includes 91 days of sales and inventory for 26 products from a fictional grocery store, so you can test without using your own data.
- **[Sample draft purchase orders](segmentos/comercio/exemplos)**: shows the results from the fictional data: 10 products below minimum stock and the text of each supplier’s purchase order.
- **[Automated tests](tests/test_kit.py)**: run 19 checks covering the business profiles, the restocking calculations, the reviewer, and the replacement of personal data with codes.

---

## Technical setup

Tested on Ubuntu 24.04 with Python 3.12, Claude Code 2.1.353, and Codex CLI 0.179.0 on 21/12/2026. Requires only Python, with no additional dependencies.

```bash
git clone https://github.com/inematds/exb-negocios.git && cd exb-negocios
python3 -m unittest discover -s tests          # 19 testes
python3 -m kit fichas                          # as 7 fichas
python3 -m kit fichas --segmento comercio      # uma ficha, com os 12 campos
python3 -m kit regras                          # o que muda nas 8 regras
python3 -m kit comercio --data 2026-12-18      # roda a reposição e o revisor com os dados fictícios
python3 -m kit pseudonimiza leads.csv --colunas nome,telefone --saida leads-codigo.csv --chave chave.csv
python3 -m kit pedido                          # o pedido para colar na IA
```

Run either agent from inside `segmentos/comercio/`:

```bash
claude -p "Reposição da semana, com data de hoje 2026-12-18. Siga as regras e a skill desta pasta."
codex exec -s workspace-write "Reposição da semana, com data de hoje 2026-12-18. Siga as regras do AGENTS.md e a skill em .claude/skills/reposicao/SKILL.md."
```

Both agents find 10 products below the minimum stock level, estimate the cost at R$ 8.779,60, and get an `OK` from the reviewer. See the full test results in [TESTES.md](TESTES.md) (in Portuguese).

### What the tests cover

The tests cover all 7 worksheets with their 12 fields and the AL3/AL4/AL5 levels, as well as the 8 rules (only 1 and 7 are adapted) and the absence of customer-facing channels at AL3. The pseudonymization tests verify column replacement and confirm that processing stops if free text contains a Brazilian taxpayer ID (CPF), phone number, or email address. The Retail tests cover deterministic fictional data, ABC analysis, ordering only items below the minimum stock level, ordering in whole lots, accounting for bread’s shelf life, and confirming that the reviewer approves correct results and catches errors. The scripts contain no code for sending email, WhatsApp messages, or HTTP requests.

### Files

| File | Purpose |
|---|---|
| `VISAO.md` | the vision document and the kit’s single source for worksheets and rules |
| `kit/` | `python3 -m kit` provides worksheets, rules, local pseudonymization, and the prompt |
| `segmentos/comercio/AGENTS.md`, `CLAUDE.md` | Retail rules (Claude Code reads them through `@AGENTS.md`) |
| `segmentos/comercio/.claude/skills/reposicao/SKILL.md` | the replenishment procedure (Codex finds it through `.agents/skills/`) |
| `segmentos/comercio/dados/` | `gerar.py` and the fictional CSV files for Mercadinho Exemplo (91 days, 26 products, 5 suppliers) |
| `segmentos/comercio/reposicao.py` | runs ABC analysis, finds items below the minimum stock level, calculates order quantities, and drafts an order for each supplier |
| `segmentos/comercio/revisor.py` | the reviewer recalculates everything independently |
| `segmentos/comercio/rotinas/` | weekly routine (systemd, Mondays at 7 a.m.) |
| `segmentos/comercio/exemplos/` | sample output from 18/12/2026 |
| `tests/test_kit.py` | the test suite |
| `TESTES.md` | what was tested with the agents and what was left untested |

## The process from start to finish

Legend: 🧠 session with Nei · ⚙️ script · 🤖 agent (`claude -p`, Codex, or a subagent).

| # | Step | Command | Who |
|---|---|---|---|
| 1 | Write the vision and validate it with an independent reviewer (Fable) | `VISAO.md`; `revisor-nota.py registra --fluxo exb-negocios …` | 🧠 + 🤖 |
| 2 | Generate the fictional data | `python3 segmentos/comercio/dados/gerar.py` | ⚙️ |
| 3 | Run the test suite | `python3 -m unittest discover -s tests` | ⚙️ |
| 4 | Test the skill with both agents and verify the safeguard | commands in [TESTES.md](TESTES.md) (in Portuguese) | 🤖 |
| 5 | Define the guide’s focus, create the images, write the content, assemble the page, and translate it | `~/projetos/output/exb-negocios-guia/` + `novo-guia.py exb-negocios --monta` / `--idiomas` | ⚙️ + 🤖 |
| 6 | Check against the standard and review | `pronto-para-revisar.py ~/projetos/exb-negocios` + independent reviewer | ⚙️ + 🤖 |
| 7 | Publish | commit + push. Pages serves `https://inematds.github.io/exb-negocios/guia/en/`. Update the portal using the `atualiza-portal` skill. | 🧠 |
| 8 | Videos (lives1, lives3, lives11, 16:9 + Shorts) | batch script `~/projetos/output/ev-exb-negocios/rodar.sh` | ⚙️ + 🤖 |

## License

MIT.