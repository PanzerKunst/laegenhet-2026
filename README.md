# Lägenhetsanalys Stockholm

Analyserar bostadsrätterna i din lista på Booli och bygger en rapport på svenska,
`Analys lägenheter från <datum>.pdf`. För varje bostad: bedömt slutpris och maxbud ur jämförbara
försäljningar, föreningens ekonomi, riskerna och en plats i rangordningen.

Analysen görs av en AI-agent, Claude Code eller Codex, som följer en skill i det här repot.

## Installera

1. [Python](https://www.python.org/) 3.14 och paketen:

   ```
   pip install reportlab Pillow pypdf pymupdf
   ```

2. Ett tillägg som låter agenten styra din egen Chrome, där du är inloggad på Booli:
   - **Claude Code:** Claude in Chrome
   - **Codex:** Codex Chrome-tillägg, som ställs in i Codex skrivbordsapp

### Bara för Claude Code

Skillen ligger i `.agents/skills`, men Claude Code letar i `.claude/skills`. Skapa länken en gång, från
repots rot, innan du kör skillen:

- Windows: `cmd /c "mkdir .claude & mklink /J .claude\skills .agents\skills"`
- Mac och Linux: `mkdir -p .claude && ln -s ../.agents/skills .claude/skills`

Försvinner länken när du byter gren skapar samma kommando den igen.

## Kör

Starta agenten i repots rot och ange från vilket datum visningarna ska räknas, i dag eller senare:

- Claude Code: `/update-analysis 2027-01-10`
- Codex: `$update-analysis 2027-01-10`

Första gången frågar agenten efter adressen till din lista på booli.se: en sparad lista, eller en enda
bostads sida. Den sparas i `src/listadress.txt`, som inte följer med till git. Ändra filen för att byta
lista.

Rapporten hamnar i repots rot.

Reglerna för analysen står i `AGENTS.md` och värderingsmodellen i `MODELL.md`.
