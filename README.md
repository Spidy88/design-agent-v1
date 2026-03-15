# Designing Unreal Expeditions — Publication

A complete product design process documented as a blog post, from one-paragraph idea to pixel-ready pages. The entire process was conducted as a conversation between a human and an AI design partner.

## Quick start

```bash
# Serve locally
cd publication
python3 -m http.server 8080
# Open http://localhost:8080
```

Or deploy to GitHub Pages — just point it at this folder.

## Structure

```
publication/
├── index.html                  # Blog post (entry point)
├── transcript/
│   ├── parsed.json             # Structured timeline (140 messages, 6 chapters)
│   └── parser.py               # Script to regenerate parsed.json (requires local raw.jsonl)
├── artifacts/                  # All design artifacts
│   ├── discovery/              # Brief, features, flows
│   ├── architecture/           # Sitemap, responsive strategy, wireframes
│   ├── style/                  # Design tokens, Tailwind config
│   ├── components/             # Registry + 23 JSX source files
│   └── changelog/              # 9 stage completion entries
├── previews/                   # Self-contained HTML previews (browsable)
│   ├── style/                  # 5 token candidate previews
│   ├── components/             # 10 component variant previews
│   └── pages/                  # 3 final page assemblies
├── pipeline/                   # Design agent source code
│   ├── orchestrator.py         # Master stage controller
│   ├── scaffold.py             # Stage 0: project init
│   ├── discovery.py            # Stage 1: brief, features, flows
│   ├── ia.py                   # Stage 2: sitemap, wireframes
│   ├── style.py                # Stage 3: token candidates
│   ├── components.py           # Stage 4: component generation
│   ├── assembly.py             # Stage 5: page composition
│   ├── CLAUDE.md               # AI system prompt
│   ├── SPEC.md                 # Pipeline specification
│   └── eval/                   # Visual quality evaluation scripts
├── remotion/                   # Future video compositions
└── assets/                     # Blog CSS + JS
```

## Regenerating the parsed transcript

```bash
cd transcript
python3 parser.py
```

## Timeline

- **March 8, 2026** — Project started, discovery phase
- **March 8–12** — IA, style direction, component generation
- **March 12–13** — Page assembly
- **March 13** — Self-evaluation protocol established
- **March 14** — Publication generated
