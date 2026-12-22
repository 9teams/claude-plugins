# 9TEAMS-plugins voor Claude

English version: [README.md](README.md)

Deze repository is een marketplace voor Claude Code met één plugin, `9teams`. Die verbindt Claude met 9TEAMS, zodat
je vanuit een gesprek issues, requests, memo's, scenario's, taken en lijsten kunt zoeken, lezen, aanmaken en
bijwerken, met je eigen 9TEAMS-account.

| Plugin | Wat ze toevoegt |
|---|---|
| `9teams` | De verbinding met de gehoste MCP-server van 9TEAMS, aangemeld met je eigen API-sleutel, en de skill `/9teams:workflow` met de werkwijze |

De plugin bevat geen scripts en geen geheimen. De regels dwingt de server van 9TEAMS zelf af: hij geeft een playbook
dat Claude eerst leest, en hij aanvaardt een schrijfactie alleen met de bevestigingscode van het voorbeeld dat jij
goedkeurde. Je ziet dus precies wat er geschreven wordt voordat het gebeurt.

De server staat op `https://mcp.9teams.com/mcp` (streamable HTTP). De plugin stuurt je sleutel bij elke aanroep mee
in de kop `Authorization: Bearer <jouw sleutel>`; de server bewaart niets en geeft hem door aan 9TEAMS, dus je hebt
precies de rechten van je sleutel.

## Laat je eigen agent Mijn werk opvolgen (0.3.0)

`/9teams:my-work-loop` doet één ronde: hij leest wat op jou wacht en wat in je projecten veranderde, doet zelf alleen
wat je in 9TEAMS toeliet (standaard niets), stelt de rest voor of vraagt het, en geeft je hoogstens vijf beslissingen.
Hij stuurt nooit mail, deelt niet, wijzigt geen toegang en verwijdert niets. Beperk hem tot enkele projecten met
`/9teams:my-work-loop projects=12,15`.

Op een schema (standaard elke 2 uur op werkdagen van 08:00 tot 18:00):

- Desktop-app: maak een geplande taak met de opdracht `/9teams:my-work-loop` en het aangepaste schema
  `0 8-18/2 * * 1-5`. Ze draait zolang de app open is en de computer wakker.
- Terminal: `/loop 2h /9teams:my-work-loop`, zolang die sessie open is.

In 9TEAMS toont de pagina **Met mijn eigen agent** (vanuit Mijn werk of je gebruikersinstellingen) de stappen en de
laatste rondes.

## Nieuw in 0.2.0

Werk de plugin bij (punt 3) om dit te krijgen, allemaal via dezelfde server en je eigen sleutel:

- **Lijsten en registers**: lijsten lezen, een rij met zijn commentaar en voorstellen bekijken, een nieuwe lijst maken
  en een wijziging voorstellen die iemand in de app aanvaardt of weigert. Elk project kan een beslissingsregister
  hebben.
- **Scenario's en terugkerende controles**: de stappen van een scenario bijwerken (status, uitkomst, eigenaar,
  einddatum) en de run van deze maand van een terugkerende controle starten vanuit die van vorige maand.
- **Projectopstart**: de opstartlijst van een project lezen, de punten beantwoorden met bronnen en bronnen koppelen.
- **Opdrachten**: zeg "Doe 9TEAMS-opdracht H-1042" en Claude pakt de opdracht op die in 9TEAMS gemaakt werd, werkt ze
  af en meldt terug.
- **Vergaderingen**: de volgende vergadering plannen, aanwezigheid bijhouden, het vergaderdeck lezen en bijwerken.
- **Presentaties**: een presentatie maken, wijzigingen voorstellen, delen en publiceren.
- **Statusrapporten**: statusrapporten maken, lezen, vergelijken en versturen.
- **Rapporten en werkruimtes**: rapporten uit de catalogus uitvoeren en er een werkruimte mee bouwen.
- **Projectplaybook en onboarding**: wijzigingen aan het playbook van een project voorstellen en bekijken wat een
  nieuw lid of een vertrek inhoudt.
- **Bestanden en mail**: de bestanden van een project tonen, mail zoeken en lezen die je aan 9TEAMS koppelde.
- **Zoeken en commentaar**: in één project of in alle zoeken, volgers toevoegen, je eigen commentaar bewerken.
- **Betere antwoorden**: elk 9TEAMS-object in een antwoord is een link, Claude vraagt eerst door voor hij iets
  groters bouwt, en een Meelezer wordt nooit als eigenaar voorgesteld.

## 1. Maak je API-sleutel in 9TEAMS

1. Open 9TEAMS in je browser en ga naar je profiel, sectie **API keys**.
2. Maak een sleutel. Geef hem een naam die je herkent (bijvoorbeeld de naam van je laptop) en alleen de rechten die
   je nodig hebt. Zonder **write** kan Claude lezen en commentaar geven, maar elke wijziging (velden, nieuwe
   documenten, rijen in lijsten) wordt geweigerd met een 403. Eigenaars, beheerders en managers van een account kunnen sleutels maken.
3. Kopieer de sleutel. 9TEAMS toont hem maar één keer. Behandel hem als een wachtwoord: niet in een chat, mail of
   bestand plakken.

Je kunt een sleutel daar altijd intrekken, bijvoorbeeld als een laptop verloren is.

## 2. Installeren

### Desktop-app (tab Code)

1. Klik in een sessie in de tab Code op **+** naast het invoerveld en kies **Plugins** (of **Add plugins**), dan
   **Browse plugins**.
2. Staat de marketplace `9teams` er niet bij, voeg hem dan één keer toe vanuit een terminal (zie hieronder) of vraag
   je beheerder om hem vooraf te registreren (deel 4).
3. Kies `9teams`, installeer met scope **user** en plak je API-sleutel wanneer het venster erom vraagt. Laat het adres
   van de server zoals het is.
4. Herstart de sessie. Typ `/mcp`: de server `plugin:9teams:9teams` moet als verbonden (connected) staan. Vraag
   Claude dan "Welke 9TEAMS-projecten kan ik openen?": hij leest het playbook en somt ze op.

### Terminal (Claude Code CLI)

```bash
claude plugin marketplace add 9teams/claude-plugins
```

```bash
claude plugin install 9teams@9teams
```

`claude plugin install` vraagt de sleutel niet. Start Claude Code en typ:

```text
/plugin configure 9teams@9teams
```

Plak daar je sleutel. Hij gaat naar de beveiligde opslag van je besturingssysteem (op macOS de sleutelhanger), nooit
naar een instellingenbestand. Herstart Claude Code en kijk met `/mcp` of `plugin:9teams:9teams` verbonden is.

### Windows

- De desktop-app brengt zijn eigen `claude.exe` mee en zet `claude` niet in je PATH. Roep hem in PowerShell aan met
  het volledige pad, onder `%LOCALAPPDATA%\Claude-Data\...\claude-code\<versie>\claude.exe`.
- Is `/plugin configure` in de desktop-app niet bruikbaar, zet de sleutel dan vanuit PowerShell. Plak deze ene regel
  in PowerShell (geen `.ps1`-bestand, dus de execution policy staat niet in de weg). Hij vraagt de sleutel zonder hem
  te tonen en bewaart hem zoals `/plugin configure` dat doet:

```powershell
$k = Read-Host 'API key' -AsSecureString; $exe = (Get-ChildItem "$env:LOCALAPPDATA\Claude-Data" -Recurse -Filter claude.exe -ErrorAction SilentlyContinue | Where-Object FullName -like '*claude-code*' | Sort-Object LastWriteTime | Select-Object -Last 1).FullName; @{ api_key = [System.Net.NetworkCredential]::new('', $k).Password } | ConvertTo-Json -Compress | & $exe plugin configure 9teams@9teams --values-stdin
```

  Herstart daarna de sessie en kijk met `/mcp` of `plugin:9teams:9teams` verbonden is.

## 3. Bijwerken

Een nieuwe versie komt pas bij je na een update:

```bash
claude plugin marketplace update 9teams
```

```bash
claude plugin update 9teams@9teams
```

Herstart daarna Claude Code. In de desktop-app kan het ook vanuit het paneel met plugins. Je sleutel en je
instellingen blijven behouden.

## Sleutel of adres van de server wijzigen

- Nieuwe sleutel: `/plugin configure 9teams@9teams` en plak de nieuwe sleutel.
- De plugin praat standaard met productie. Wil je een andere omgeving van 9TEAMS gebruiken, bijvoorbeeld staging, zet
  dan de optie **9TEAMS MCP server address** in `/plugin configure 9teams@9teams` (of in `/config`) op het adres dat
  9TEAMS je geeft (staging: `https://mcp.betateams.com/mcp`), en gebruik een sleutel die in die omgeving gemaakt is. Terug naar productie: vul het adres van
  productie opnieuw in: `https://mcp.9teams.com/mcp`.

## 4. Voor beheerders: vooraf registreren voor een team

Zet dit in de beheerde instellingen (managed settings) van je organisatie, zodat elke gebruiker de marketplace ziet en
de plugin ingeschakeld krijgt:

```json
{
  "extraKnownMarketplaces": {
    "9teams": {
      "source": { "source": "github", "repo": "9teams/claude-plugins" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "9teams@9teams": true
  }
}
```

Elke gebruiker maakt en vult nog steeds zijn eigen API-sleutel in (deel 1 en 2): de sleutel bepaalt wat hij ziet en
mag, en wordt nooit gedeeld. `autoUpdate` staat standaard uit voor marketplaces van derden; aanzetten houdt iedereen op
de laatste versie. Beperkt je organisatie marketplaces met `strictKnownMarketplaces`, voeg dan
`{ "source": "github", "repo": "9teams/claude-plugins" }` aan die lijst toe.

## Namen van de tools

Tools uit een plugin heten `mcp__plugin_9teams_9teams__<tool>`. Had je vroeger zelf een MCP-server voor 9TEAMS
geregistreerd, dan heetten de tools `mcp__9teams__<tool>`: pas regels voor rechten of skills aan die ze bij naam
noemen, en verwijder de oude server zodra je overgestapt bent.

## Voor wie bijdraagt

- Elke wijziging onder `plugins/9teams/` vraagt een hogere `version` in zowel `plugins/9teams/.claude-plugin/plugin.json`
  als `.claude-plugin/marketplace.json`. Zonder verhoging houden gebruikers de oude bestanden. CI controleert dat.
- CI draait ook `claude plugin validate` op Linux, macOS en Windows, en controleert dat niets privés (e-mailadressen,
  lokale paden, tekenreeksen die op sleutels lijken, interne adressen) in deze openbare repository belandt.
- Lokaal: `python3 tests/check_repo.py`, `python3 tests/check_public.py` en `claude plugin validate --strict .`.
