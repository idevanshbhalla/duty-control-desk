# Import duty control desk

Suggests six-digit tariff codes for products, with past customs rulings as evidence.
A person will approve every uncertain code. It never files anything with customs.

**Status:** in progress. Data loading works. There is no classifier yet, and no accuracy
has been measured.

## Run it

Needs Docker Desktop and [uv](https://docs.astral.sh/uv/).

1. Copy `.env.example` to `.env` and choose a password.
2. `docker compose up -d --wait`
3. `uv run python -m dutydesk.hscodecomp`
4. `uv run python -m dutydesk.rulings`
5. `uv run pytest`
6. `uv run python -m dutydesk.tariff`
7. `uv run python -m dutydesk.splits`

## Data

| Data | Source | Licence |
|---|---|---|
| 632 test products | [HSCodeComp](https://huggingface.co/datasets/ATH-MaaS/HSCodeComp) | Apache-2.0 |
| US customs rulings, 2012 to 2026 | [cbp-rulings-past-2012](https://huggingface.co/datasets/fklc/cbp-rulings-past-2012) | MIT |
| US tariff, 2026 Revision 24 | [USITC](https://hts.usitc.gov/) | US government publication |

The ruling descriptions were extracted by AI models and may contain errors. The data does
not show which rulings were later revoked.