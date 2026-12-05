# recommended-games

The cross-promotion feed for every WebKedi game. Each game built on
[game-core](https://github.com/benahmetcelik/game-core) v0.1.6+ reads it at runtime through `GameCore.Advertising.CrossPromo`:

```
https://raw.githubusercontent.com/benahmetcelik/recommended-games/main/games.json
```

You don't need to update any app when you edit this file. Games re-download it at most every 6 hours (ETag-cached), and the
build tool also reads it to fill Android `<queries>` and the iOS `LSApplicationQueriesSchemes` list, so games can skip titles
that are already installed.

**This repo must stay public.** Raw URLs only work without authentication on public repos.

## Rules

- **No rewards.** Never give coins, items or any other reward for installing or opening another game. It breaks
  Apple 3.2.2 and Google Play's incentivized-install policy.
- **All audiences.** Every entry must be a game from this portfolio that is suitable for all ages (the games are mixed-audience / Families).
  The app shows a parental gate before opening a store link for child users.

## Adding a game (required for every new game)

1. Copy the 256×256 icon: `sips -Z 256 <game>/Assets/Art/Icon.png --out icons/<id>.png`
2. Add an entry to `games.json`:

```json
{
  "id": "water-sort",                       // repo / folder name
  "active": true,                           // false hides it everywhere without deleting
  "weight": 1,                              // relative pick chance
  "bundleId": "com.benahmetcelik.watersort", // same on Android and iOS; used to skip self and installed games
  "playStore": true,                        // listed on Google Play
  "appStoreId": "6837890192",               // numeric App Store id; "" = not on iOS yet
  "icon": "icons/water-sort.png",           // relative to this repo (or an absolute https URL)
  "title":   { "en": "Water Sort", "tr": "Water Sort" },
  "tagline": { "en": "≤ 50 chars", "tr": "≤ 50 karakter" }
}
```

3. Validate the file, then commit and push to `main`:

```bash
python3 validate.py
```

`validate.py` checks the JSON, required and misspelled keys, duplicate ids, icon size (256×256 PNG), text lengths and
the targeting fields below. GitHub runs it on every push too; a red run means the games are reading a broken feed, so fix it at once.

## Targeting and frequency (optional, game-core v0.1.12+)

Leave these out to promote a game everywhere, as before. Older game versions ignore them.

```json
{
  "countries": ["TR", "DE"],     // only on devices in these countries; unknown country does not match
  "languages": ["tr"],           // only for these device languages (ISO 639-1)
  "startsAt": "2026-12-20",      // first UTC day shown (included)
  "endsAt": "2026-12-31",        // last UTC day shown (included)
  "maxImpressions": 5,           // most automatic cards of this game one device ever sees
  "minHours": 72                 // hours before the same device sees an automatic card of this game again
}
```

Fields combine with AND, values inside a list with OR. `maxImpressions` and `minHours` limit only the automatic card
at natural breaks; the "More Games" list in Settings always shows every matching game. These limits come on top of the
remote-config caps (`crosspromo.*`), never instead of them. The country comes from the shared backend's daily ping
(Cloudflare country, no address stored), so a brand-new install has no country until its first ping answers.

## Measuring

Games on game-core v0.1.12+ count every card shown, button tapped and store page opened on the shared backend
(`play-api.webkedi.com`, repo `game-backend`) as plain daily counters per source game, promoted game and placement.
`game-backend/stats.py` prints impressions, clicks and click-through rate per promoted game. Use it to set `weight`:
raise it for games that get clicks, lower it or add `maxImpressions` for games nobody taps.

Installed-game detection uses the iOS URL scheme `webkedi-<last part of bundleId>`, for example `webkedi-watersort`. The game-core build tool
registers it automatically, so you don't add anything per game.
