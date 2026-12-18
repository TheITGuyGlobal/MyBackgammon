# Releasing

## Signing
- Debug builds use `app/debug.keystore`, a public key that the sister apps share. A debug build from any machine installs over another.
- Release builds read the key from `MYBACKGAMMON_KEYSTORE`, `MYBACKGAMMON_KEYSTORE_PASSWORD` and
  `MYBACKGAMMON_KEY_ALIAS`, which the Release workflow sets from the secrets below. A release build on your own computer
  must set `MYBACKGAMMON_KEY_ALIAS` to the key's alias (the default, `mybackgammon`, is not the shared key's). Without
  them, a release build uses the debug key.

## Releases
- `release.yml` (a copy of MyTVLauncher's) builds the signed APK and publishes a GitHub release with it and
  `SHA256SUMS.txt`. It also uploads the app bundle to Google Play's closed testing track (see **Google Play**). Start it from the Actions tab on `main` ("Run workflow"): it tags `v<versionName>`.
- It does not run the tests again. It checks that the commit is a merged pull request whose CI passed.
- The release key is the owner's shared key, in the organisation secrets `RELEASE_KEYSTORE_2_BASE64` (the keystore file
  in base64) and `RELEASE_KEYSTORE_2_PASSWORD`. The Release workflow uses the keystore's only key, with the keystore's
  password. MyPlexPlayer uses the same key. The repository secrets `MYBACKGAMMON_KEY_ALIAS` and `MYBACKGAMMON_KEY_PASSWORD` override them. Without the key
  secrets, a 0.x release is a pre-release signed with the public debug key, and a 1.x release stops.
- Keep the keystore and its password safe: each update must be signed with the same key.
- Versions `0.x` are pre-releases. `1.x` and later are full releases.

## Google Play
- **The listing:** the **Play listing** workflow sends the text and the pictures in `store/` (see store/README.md).
- **Closed testing:** each release uploads its `.aab` to the closed testing track (**Closed testing - Alpha** in Play
  Console, `alpha` in the API), with its notes, cut to Play's 500 characters, as "What's new".
  - The bundle is also kept on the release run's page under **Artifacts**, for 90 days, as
    `MyBackgammon-<version>-play-bundle`.
  - Play re-signs the app with its own key, so a Play install and a GitHub APK cannot update each other.
  - Only a build signed with the release key goes to Play: Play refuses the public debug key.
- **The release's status:** the upload is a draft until the repository variable `PLAY_RELEASE_STATUS` is `completed`.
  Play takes only drafts for an app that is not published yet. Send each draft to testers from Play Console.
  - After the first release has gone to testers, set `PLAY_RELEASE_STATUS` to `completed`. Each release then goes to
    testers once Play has reviewed it.
  - `PLAY_NOTES_LANGUAGE` is the language of "What's new", `en-GB` unless set. It must be one of the listing's languages.
- **If the upload fails** after the GitHub release is out: run the **Play upload** workflow from the Actions tab on
  `main`, with the release's tag (for example `v1.0.0`). It uploads that release's own bundle again.

### One-time set-up
1. **The service account:** the organisation secret `PLAY_SERVICE_ACCOUNT_JSON` holds the JSON key of the sister apps' service
   account. In Play Console › *Users and permissions*, give its email MyBackgammon under *App permissions*, with
   **Release apps to testing tracks** and **Manage store presence** (for the listing).
2. **The release key:** the signing secrets above. Play keeps the first upload's key as the app's upload key.
3. **The first release:** if Play refuses the first upload through its API (some apps need one by hand), upload the
   `.aab` from the release run's Artifacts in Play Console › *Closed testing - Alpha* › *Create new release*.
4. **Testers:** in Play Console › *Closed testing - Alpha* › *Testers*, add an email list or a Google Group.
5. **The forms:** Play Console's *App content* pages and the category, with the answers in store/README.md.

