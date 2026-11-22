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
python3 -m json.tool games.json > /dev/null && echo valid
```

Installed-game detection uses the iOS URL scheme `webkedi-<last part of bundleId>`, for example `webkedi-watersort`. The game-core build tool
registers it automatically, so you don't add anything per game.
