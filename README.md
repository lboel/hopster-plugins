# HopsterEvents für Claude und ChatGPT

HopsterEvents ist das Plugin von [Hopster](https://hopster.app). Es findet Veranstaltungen und dauerhafte Ausflugsziele für Familien in Münster und im Münsterland. Dieses Paket verbindet deinen KI-Assistenten mit dem öffentlichen Hopster-MCP-Server unter `https://hopster.app/api/mcp`. Ergebnisse erscheinen als interaktive Karten mit Bild, Datum, Ort, Familien- und Anmeldehinweis, dazu eine Detail- und eine Kartenansicht.

Hopster verkauft keine Tickets, meldet dich nicht bei Veranstaltern an und veröffentlicht keine Termine in deinem Namen.

## Was es kann

Der Server bietet sieben Werkzeuge:

| Werkzeug | Konto nötig? | Was es tut |
|---|---|---|
| `search_public_events` | nein | Veröffentlichte Veranstaltungen nach Ort, Zeitraum, Alter, Kategorie und Anmeldung suchen |
| `search_public_places` | nein | Dauerhafte Ausflugsziele (Museen, Spielplätze, Bäder …) mit hinterlegten Öffnungszeiten suchen |
| `get_public_entry` | nein | Alle Details zu einer Veranstaltung oder einem Ort anzeigen |
| `list_my_saved_events` | ja, Lesen | Die eigene Merkliste lesen |
| `list_my_personal_hops` | ja, Lesen | Die eigenen privaten Hops lesen |
| `save_event` | ja, Lesen + persönliche Aktionen | Eine öffentliche Veranstaltung merken (keine Anmeldung, kein Ticket) |
| `create_my_personal_hop` | ja, Lesen + persönliche Aktionen | Einen privaten Hop anlegen, den nur du siehst |

Dazu kommt der Skill `familien-ausflug`: Er plant aus den Ergebnissen einen Familientag oder ein Familienwochenende.

## Installation

- **Claude Code:**

  ```
  /plugin marketplace add lboel/hopster-plugins
  /plugin install hopster-events@hopster-events
  ```

  Ohne Plugin geht es auch direkt als MCP-Server: `claude mcp add --transport http hopster https://hopster.app/api/mcp`.
- **Claude (Web, Desktop, Mobil):** unter **Customize → Connectors → Add custom connector** die Adresse `https://hopster.app/api/mcp` eintragen. Die öffentliche Suche funktioniert sofort; für Merkliste und private Hops fragt Claude bei Bedarf nach der Anmeldung bei Hopster.
- **ChatGPT:** Bis Hopster im ChatGPT-App-Verzeichnis freigegeben ist, im Entwicklermodus unter Einstellungen → Apps/Connectors einen eigenen MCP-Server mit der Adresse `https://hopster.app/api/mcp` hinzufügen.

Ausführliche Anleitung: https://hopster.app/ki-assistenten

## Welche Daten wohin gehen

- Das Paket spricht nur mit `https://hopster.app/api/mcp`. Dorthin schickt der Assistent deine Suchparameter (Ort, Zeitraum, Alter, Suchtext). Hopster ordnet sie keinem Profil zu; die IP-Adresse dient der Begrenzung von Anfragen.
- Bilder in den Widgets lädt dein Gerät direkt von `hopster.app` und vom Bilderspeicher `api.hopster.app`. Andere Hosts gibt es nicht. Im Widget gibt es keine Cookies und kein Tracking.
- Das Plugin speichert nichts lokal auf deinem Gerät.
- Auf Hopster-Seite läuft kein KI-Modell und entstehen keine KI-Kosten: Der Server durchsucht nur den Hopster-Katalog. Die Antwort formuliert dein Assistent.
- Mit verbundenem Konto sieht der Assistent deine Merkliste und deine privaten Hops, aber keine E-Mail-Adresse und keine Nutzer-ID.
- Verbindungen widerrufen: in Hopster unter **Profil → KI-Assistenten verbinden**.

Datenschutz: https://hopster.app/datenschutz#mcp · Hilfe und Kontakt: https://hopster.app/kontakt · Dokumentation: https://hopster.app/ki-assistenten

## English

HopsterEvents is the plugin for [Hopster](https://hopster.app). It finds published events and permanent places for families in Münster and the Münsterland (Germany). This package connects your AI assistant to Hopster's public MCP server at `https://hopster.app/api/mcp`; results render as interactive cards, a detail view and a map.

- **Tools:** `search_public_events`, `search_public_places` and `get_public_entry` work without an account. `list_my_saved_events` and `list_my_personal_hops` need a linked Hopster account (read access); `save_event` and `create_my_personal_hop` additionally need permission for personal actions. Hopster does not sell tickets or register you with organisers.
- **Install:** Claude Code: `/plugin marketplace add lboel/hopster-plugins`, then `/plugin install hopster-events@hopster-events`. Claude web, Desktop and mobile: add `https://hopster.app/api/mcp` as a custom connector. ChatGPT: until the directory listing is live, add it as a custom MCP server in developer mode.
- **Data:** the package only talks to `https://hopster.app/api/mcp`; widget images load from `hopster.app` and `api.hopster.app`. Nothing is stored locally, and no AI model runs on Hopster's side. Revoke access in Hopster under *Profil → KI-Assistenten verbinden*.
- **Support:** https://hopster.app/kontakt · **Docs:** https://hopster.app/ki-assistenten · **Privacy:** https://hopster.app/datenschutz#mcp

## Für Maintainer: Paket und Review-Video

`plugin.json` und `mcp.json` sind die Manifeste für das ChatGPT-Paket; `.claude-plugin/` und `.mcp.json` gehören zum Claude-Plugin. Die Basisfelder im ChatGPT-Manifest sind englisch, die deutsche Fassung steht unter `publication.translations["de-DE"]`.

Das Demo-Video für das ChatGPT-Review nimmt der Inhaber auf. Danach die URL des (nicht gelisteten) Videos als `"demo_recording_url": "https://…"` unter `extensions.com.openai.review` in `plugin.json` eintragen und mit `validate.py --require-review-media` prüfen; das Paket baut `scripts/package-hopster-plugin.sh chatgpt`. Ohne Video besteht `validate.py` im normalen Modus und meldet `review_video_provided: false`.
