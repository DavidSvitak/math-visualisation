# Vizualizace matematických konceptů

Vizualizace základních matematických konceptů na úrovni středoškolské matematiky pomocí pythonové knihovny [manim](https://www.manim.community/). 

## Rozložení repozitáře

```
.
├── functions/                # skripty se scénami, členěné podle tématu  
│   └── goniometric/          #   goniometrické funkce  
├── tools/                    # render_marked.py: najde označené skripty a vyrenderuje je  
├── .github/workflows/        # render.yml: automatické renderování na GitHubu  
└── requirements.txt          # verze manimu  
```

## Renderování

Instalace (potřebuje LaTeX a hlavičky `libcairo2-dev`, `libpango1.0-dev`):

```bash
uv venv && uv pip install -r requirements.txt
```

Skript se k renderování označí řádkem `__manim__ = "render"`. Všechny označené skripty vyrenderuje:

```bash
.venv/bin/python tools/render_marked.py render --quality l
```

Kvalita je `l` (480p), `m` (720p), `h` (1080p, výchozí) nebo `k` (4K). Výsledek je ve složce `rendered/`: pro každý skript jedno spojené video (`cos_video.mp4`) a vedle něj složka s klipy jednotlivých scén.

Jedna scéna s náhledem:

```bash
.venv/bin/manim render -pql functions/goniometric/cos_video.py AmplitudeEffect
```

## Videa z GitHubu

Po každém pushi se na GitHubu vyrenderují označené skripty, které se v něm změnily (nebo se změnil modul, který importují). Všechny najednou lze spustit ručně: **Actions → Render manim scenes → Run workflow**.

Videa jsou v artefaktu daného běhu: **Actions → konkrétní běh → Artifacts → `manim-renders-<číslo běhu>`**. Stažený zip má stejné členění jako `rendered/`, tedy např. `functions/goniometric/cos_video.mp4`. Artefakty GitHub po 90 dnech maže.
