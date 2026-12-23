# IOR OSINT Monitor
Open-source intelligence pipeline for the Indian Ocean Region. Python 3.10+, no dependencies.

| Skill | Where |
|---|---|
| OSINT collection | `osint/collect.py` (GDELT, RSS) |
| Social media monitoring | Mastodon hashtag timelines |
| Tactical report | 24 h incident table, ranked by severity |
| Strategic report | 30-day themes and week-on-week trends, plus analyst assessment |
| Regional expertise | `docs/regional_profile.md` |

## Run
    python main.py --demo      # synthetic data, offline
    python main.py             # live collection
    python -m unittest discover -s tests -t .

The strategic trend needs about two weeks of collected history. The included GitHub Action collects daily.
See `docs/methodology.md` for limits and ethics.
