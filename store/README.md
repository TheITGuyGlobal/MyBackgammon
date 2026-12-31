# Store listing

Everything for MyBackgammon's Google Play listing: the graphics, the screenshots, the gameplay video, the
listing text that the Play listing workflow sends, and the answers for Play Console's forms.

## Graphics

| File | Play Console field | Size |
|---|---|---|
| `graphics/icon-512.png` | App icon | 512 × 512, 32-bit PNG |
| `graphics/feature-graphic.png` | Feature graphic | 1024 × 500, 24-bit PNG |
| `screenshots/phone/*.png` | Phone screenshots | 1920 × 1080, 24-bit PNG |
| `screenshots/tablet/*.png` | 7-inch and 10-inch tablet screenshots | 2560 × 1600, 24-bit PNG |
| `video/gameplay.mp4` | Video (a YouTube link) | 1920 × 1080, 30 frames a second, about 52 s |

- The phone screenshots show the folded Galaxy Z Fold 6 (its cover screen, held sideways), with a caption over it.
- The tablet screenshots show the open Fold 6, with a caption on the left. The open Fold has a tablet's shape, so the
  same set goes in both tablet fields.
- Play takes a video only as a YouTube link. Upload `video/gameplay.mp4` to YouTube (public or unlisted, with ads
  off), then put its link in `listing/video-url.txt`. The MP4 is not in the repository: `make-assets.py` makes it.

The screenshots, in their order in Play (the phone set has no `8-new-match.png`: on the cover screen it needs a scroll):
1. `1-classic.png`: Backgammon for two (the Classic board)
2. `2-wood.png`: A wood board
3. `3-navy.png`: Three boards (Navy and turquoise)
4. `4-double.png`: Full match rules (a double)
5. `5-gammon.png`: Big wins are celebrated
6. `6-opening.png`: Face to face (the opening roll)
7. `7-stats.png`: Stats
8. `8-new-match.png`: Your kind of match (tablet only)

The video shows, in order: the opening roll, tap-and-tap moves, two hits, a double with four moves, a double of the
cube, each of the three boards, a gammon with its confetti, and the stats.

### Make them again

The app draws every picture itself (`app/src/test/.../ui/StoreAssetsTest.kt`). The players' names are Toby and Sam.
After a change to the app's look, run these from the repository's root:

```
./gradlew :app:testDebugUnitTest --tests '*StoreAssetsTest*' -PstoreAssets
python3 store/make-assets.py
```

- The first command writes the raw screens and the video's frames to `app/build/store/raw/`. The video's frames take
  about 8 minutes.
- The second adds the captions and makes the files above. It needs Pillow and ffmpeg (with libx264).
  `--no-video` skips the video.
- The captions are in `CAPTIONS` in `make-assets.py`, and the video's captions are in the test.

## Privacy policy

`docs/privacy.html`. Play needs its address in *App content › Privacy policy*.

- The repository is private, so GitHub Pages cannot publish it on the free plan. Publish it from a public place
  first: a public repository's GitHub Pages, or any web page you own.
- Change the policy, with a new date, if the app ever starts to use information, a permission or the network.

## Listing text

The text is in `listing/`, and the **Play listing** workflow sends it to Google Play (see below). Write it in English
(United Kingdom). Keep the feature list in step with README.md.

| File | Play Console field | Limit |
|---|---|---|
| `listing/title.txt` | App name | 30 characters |
| `listing/short-description.txt` | Short description | 80 characters |
| `listing/full-description.txt` | Full description | 4000 characters |
| `listing/video-url.txt` | Video (a YouTube link; empty for none) | |

**What's new:** each release sends its own notes from CHANGELOG.md (see RELEASING.md).

**Category:** *Board* (Games). **Tags** (if asked): backgammon, board game, two players.

**Contact email:** the developer account's email.

## Send the listing to Google Play

The **Play listing** workflow (`.github/workflows/play-listing.yml`) sends the text, the video link, the icon, the
feature graphic and the screenshots to Play, in place of what Play has. The phone set goes to *Phone screenshots*,
and the tablet set to both *7-inch* and *10-inch tablet screenshots*.

- It runs when a change to `listing/`, `graphics/` or `screenshots/` reaches `main`, and from the Actions tab
  (*Play listing* › *Run workflow*, on `main`).
- It writes the listing in en-GB, and also in the app's default language in Play Console if that is another.
- It needs the `PLAY_SERVICE_ACCOUNT_JSON` secret (see RELEASING.md › Google Play).
- Play Console asks for the rest by hand: the category, the contact email, the privacy policy's address and the
  forms below.

## Answers for Play Console

- **Price:** free. **In-app purchases:** none.
- **Ads:** no ads.
- **Data safety:** *No data collected* and *No data shared*.
  - The app asks for no runtime permissions. It has no server, no analytics and no crash reporting, and it makes no network calls.
  - The players' names, the match in play and the stats stay in the app's own storage on the device.
  - The developer has no data to delete. Uninstalling the app, or clearing its storage, removes everything.
- **Content rating (IARC questionnaire):** a board game (category *Puzzle or board game*, or the closest that the
  questionnaire offers).
  - No violence, no fear, no sexual content, no bad language and no drugs.
  - No gambling and no simulated gambling: no bets, no money, no currency of any kind. The doubling cube changes the
    points of a game in the match only.
  - No user-to-user features, no chat, no shared location and no purchases.
  - The usual result is PEGI 3 / Everyone.
- **Target audience:** 13 and over. The listing does not aim at children, so Play's Families rules do not apply.
- **App access:** all functionality is available without special access (no sign-in).
- **Government, financial, health, news or COVID-19 app:** no.
- **Sensitive permissions:** none. The app asks for no runtime or sensitive permission. Its manifest has two entries:
  - `VIBRATE`, for the thud of a hit. Android gives it at install and does not ask the player.
  - The app's own internal permission (`DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`), which AndroidX adds.
