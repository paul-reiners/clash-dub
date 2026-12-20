# clash-dub

Comparative analyses of recordings by the Clash and their dub versions.

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt

## Validate timeline data

    python3 scripts/timeline.py --validate-only \
        01-Armagideon-Time/Justice-Tonight.md

## Build an individual timeline

    bash scripts/build-timeline.sh \
        01-Armagideon-Time/Justice-Tonight.md

## Build a comparative timeline

    bash scripts/build-timeline.sh \
        01-Armagideon-Time/Armagideon-Time.md \
        01-Armagideon-Time/Justice-Tonight.md

Generated PNG and SVG files are placed in the ignored build/ directory.

## Project resources

- [Analytical listening](LISTENING_TODO.md)
- [Recreational listening](rec/RECREATIONAL_LISTENING_TODO.md)
- [Reading list](rec/READING_TODO.md)

## Source files

Only source files are maintained in this repository.
Audio recordings and generated graphics are excluded.
