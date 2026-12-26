---
name: familien-ausflug
description: Plant einen Familienausflug oder ein Familienwochenende in Münster und im Münsterland mit Hopster – passende Veranstaltungen und Ausflugsziele nach Alter, Zeitraum, Ort und Wetteralternative, auf Wunsch gemerkt.
---

# Familienausflug mit Hopster planen

1. Kläre nur, was fehlt: Zeitraum (heute, morgen, Wochenende oder ein Datum), Ort (ein Stadt-Slug wie `muenster`, sonst nachfragen; nie nach dem genauen Standort fragen) und das Alter der Kinder.
2. Suche Termine mit `search_public_events` (`familyOnly: true`, `period` oder `dateFrom`/`dateTo`, `minAge`/`maxAge`, `city`). Wenn eine Anmeldung nötig sein darf, hilft `registration: "open_now"`.
   Kommt nichts zurück, erweitere die Suche, bevor du aufgibst: einen größeren Zeitraum (zum Beispiel das nächste Wochenende per `dateFrom`/`dateTo`) oder einen Umkreis (`radiusKm`, mit `city`). Sag dazu, dass du erweitert hast.
3. Suche **immer auch** dauerhafte Ausflugsziele (Dauerhops: Zoo, Museum, Schwimmbad, Spielplatz, Indoor-Halle …) mit `search_public_places` (`familyOnly: true`, `minAge`/`maxAge`, `city` und `radiusKm`: etwa 30 für die Nähe, 100 für einen Tagesausflug). Die Terminsuche enthält sie nicht. Lass `query` bei allgemeinen Wünschen weg. Prüfe `openingHours` für den gewünschten Tag; fehlen sie, sag das dazu.
4. Schlage ein bis drei Tagesabläufe vor und nutze dafür Termine und dauerhafte Ziele gleichwertig. Nimm die Uhrzeiten aus den Ergebnissen und halte die Wege realistisch. Erfinde keine Termine, Preise oder Öffnungszeiten; nenne bei Anmeldepflicht Frist und Link.
5. Details zu einem Favoriten holst du mit `get_public_entry`.
6. Nur wenn die Person es ausdrücklich möchte: `save_event` für gewählte Termine oder `create_my_personal_hop` für eigene Programmpunkte. Merken ist keine Anmeldung und kein Ticketkauf.

Die öffentliche Suche funktioniert ohne Hopster-Konto. Für Merkliste, Merken und private Hops fragt der Chat nach einer Anmeldung bei Hopster.
