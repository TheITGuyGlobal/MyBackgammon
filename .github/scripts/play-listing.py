"""Sends the store listing in store/ to Google Play: the text, the video link, the icon, the feature graphic and the
phone and tablet screenshots. It replaces what Play has. It also checks that the closed testing track is there.

Usage: play-listing.py  (the service account's JSON key in the environment variable PLAY_SERVICE_ACCOUNT_JSON)

It writes the listing in en-GB, and in the app's default language in Play Console if that is another. It needs google-auth and requests.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

PACKAGE = "com.biskyt.mybackgammon"
API = f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PACKAGE}"
UPLOAD = f"https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications/{PACKAGE}"
STORE = Path(__file__).resolve().parents[2] / "store"
CLOSED_TRACK = "alpha"
TRIES = 3



def shots(kind: str) -> list[str]:
    return sorted(f"screenshots/{kind}/{p.name}" for p in (STORE / "screenshots" / kind).glob("*.png"))


# Each kind of picture in Play, and its files in store/, in the order Play shows them. The open screen has a tablet's
# shape, so one set goes in both tablet fields.
TABLET = shots("tablet")
IMAGES = {
    "icon": ["graphics/icon-512.png"],
    "featureGraphic": ["graphics/feature-graphic.png"],
    "phoneScreenshots": shots("phone"),
    "sevenInchScreenshots": TABLET,
    "tenInchScreenshots": TABLET,
}


def fail(message: str) -> None:
    # An annotation on the run (GitHub Actions), so the reason shows on the run's page.
    print(f"::error::{message}")
    sys.exit(1)


class Play:
    def __init__(self, key: dict):
        credentials = service_account.Credentials.from_service_account_info(
            key, scopes=["https://www.googleapis.com/auth/androidpublisher"]
        )
        credentials.refresh(Request())
        self.session = requests.Session()
        self.session.headers["Authorization"] = f"Bearer {credentials.token}"

    def call(self, method: str, url: str, **kwargs) -> dict:
        """Play's answer. A refusal stops the run, with Play's reason."""
        reply = self.session.request(method, url, timeout=120, **kwargs)
        if not reply.ok:
            try:
                message = reply.json()["error"]["message"]
            except (ValueError, KeyError):
                message = reply.text[:500]
            fail(f"Play answered {reply.status_code} to {method} {url.split(PACKAGE)[-1] or '/'}: {message}")
        return reply.json() if reply.content else {}


def text(name: str) -> str:
    return (STORE / "listing" / name).read_text(encoding="utf-8").strip()


def send(play: Play) -> bool:
    """One Play edit with the whole listing. False when its commit failed (another edit, a release's, came first)."""
    edit = play.call("POST", f"{API}/edits")["id"]
    edits = f"{API}/edits/{edit}"
    default = play.call("GET", f"{edits}/details")["defaultLanguage"]
    # The text is UK English. Each release's notes are in en-GB too, so en-GB is always a listing language.
    languages = sorted({default, "en-GB"})
    print(f"Default language in Play Console: {default}. Listing languages sent: {', '.join(languages)}")

    for language in languages:
        listing = {
            "language": language,
            "title": text("title.txt"),
            "shortDescription": text("short-description.txt"),
            "fullDescription": text("full-description.txt"),
            "video": text("video-url.txt"),
        }
        play.call("PUT", f"{edits}/listings/{language}", json=listing)
        print(f"{language}: {listing['title']}, video: {listing['video'] or 'none'}")
        for kind, files in IMAGES.items():
            pictures = [(STORE / file).read_bytes() for file in files]
            there = play.call("GET", f"{edits}/listings/{language}/{kind}").get("images", [])
            if [i.get("sha1") for i in there] == [hashlib.sha1(p).hexdigest() for p in pictures]:
                print(f"{language} {kind}: {len(files)} picture(s), the same as in Play")
                continue
            play.call("DELETE", f"{edits}/listings/{language}/{kind}")
            for data in pictures:
                play.call(
                    "POST",
                    f"{UPLOAD}/edits/{edit}/listings/{language}/{kind}?uploadType=media",
                    data=data,
                    headers={"Content-Type": "image/png"},
                )
            print(f"{language} {kind}: {len(files)} picture(s)")

    tracks = [t["track"] for t in play.call("GET", f"{edits}/tracks").get("tracks", [])]
    print(f"Tracks: {', '.join(tracks)}")
    if CLOSED_TRACK not in tracks:
        fail(f"No closed testing track '{CLOSED_TRACK}' in Play Console")

    # A new app's changes cannot go for review by themselves: Play Console sends them with the first release.
    reply = play.session.post(f"{edits}:commit", timeout=120)
    if not reply.ok and "changesNotSentForReview" in reply.text:
        reply = play.session.post(f"{edits}:commit?changesNotSentForReview=true", timeout=120)
        if reply.ok:
            print("Saved in Play Console. Send the changes for review there (Publishing overview).")
    elif reply.ok:
        print("Saved in Play Console.")
    if not reply.ok:
        print(f"::warning::Play answered {reply.status_code} to the commit: {reply.text[:300]}")
    return reply.ok


def main() -> None:
    key = os.environ.get("PLAY_SERVICE_ACCOUNT_JSON", "")
    if not key.strip():
        fail("No PLAY_SERVICE_ACCOUNT_JSON secret (see RELEASING.md › Google Play)")
    play = Play(json.loads(key))
    # Play keeps one open edit for each app: a release's upload at the same time makes this commit fail. Then the
    # whole listing goes again, in a new edit.
    for attempt in range(TRIES):
        if send(play):
            return
        if attempt + 1 < TRIES:
            time.sleep(60)
    fail(f"Play did not save the listing in {TRIES} tries")


if __name__ == "__main__":
    main()
