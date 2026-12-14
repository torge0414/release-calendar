"""Regression tests for manifest-driven, atomic calendar publication."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import apply_publication
import check_data
import refresh_publication_base


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "candidates" / "posters").mkdir(parents=True)
        (self.root / "img").mkdir()
        self.months = [(2026, 11), (2026, 12), (2027, 1)]
        self.movie = {
            "title": "旧电影", "sid": "100", "url": "https://movie.douban.com/subject/100/",
            "date": "2026-11-10", "year": 2026, "month": 11, "day": 10,
            "score": 7.0, "votes": 1000, "poster": "img/movie_100.jpg",
        }
        self.game = {
            "title": "旧游戏", "date": "2026-11-12", "year": 2026, "month": 11, "day": 12,
            "mc": None, "plats": [{"key": "steam", "url": "https://store.steampowered.com/app/300/"}],
            "cover_img": "img/game_300.jpg",
        }
        self.data = {
            "movies": self.document("movies", [self.movie]),
            "games": self.document("games", [self.game]),
        }
        for kind, document in self.data.items():
            self.write_data(kind, document)
        (self.root / "img" / "movie_100.jpg").write_bytes(b"\xff\xd8\xffold")
        (self.root / "img" / "game_300.jpg").write_bytes(b"\xff\xd8\xffgame")
        self.manifest = self.root / "candidates" / "publish.json"

    def tearDown(self):
        self.temporary.cleanup()

    def document(self, key, first_items):
        return {
            "fetched_at": "keep-me", "updated": "keep-me-too", "source": "unchanged",
            "groups": [
                {"year": year, "month": month, "label": f"{year}年{month}月",
                 key: copy.deepcopy(first_items) if (year, month) == self.months[0] else []}
                for year, month in self.months
            ],
        }

    def write_data(self, kind, document):
        (self.root / apply_publication.SPECS[kind]["file"]).write_text(
            json.dumps(document, ensure_ascii=False), encoding="utf-8"
        )

    def entry(self, kind, identity, title, day, month=11, year=2026):
        date = f"{year:04d}-{month:02d}-{day:02d}"
        common = {"title": title, "date": date, "year": year, "month": month, "day": day}
        if kind == "movies":
            return {**common, "sid": str(identity), "url": f"https://movie.douban.com/subject/{identity}/",
                    "score": None, "votes": 0, "poster": f"img/movie_{identity}.jpg"}
        return {**common, "mc": 80,
                "plats": [{"key": "steam", "url": f"https://store.steampowered.com/app/{identity}/"}]}

    def publish(self, movies=None, games=None, remove_movies=None, remove_games=None, base="current"):
        manifest = {
            "version": 1,
            "movies": {"upsert": movies or [], "remove": remove_movies or []},
            "games": {"upsert": games or [], "remove": remove_games or []},
        }
        if base == "current":
            manifest["base"] = apply_publication.manifest_base(self.root)
        elif base is not None:
            manifest["base"] = base
        self.manifest.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
        return apply_publication.apply(self.root)

    def snapshot(self):
        return {
            name: (self.root / name).read_bytes()
            for name in ("movies.json", "releases.json")
        }

    def assert_rejected(self, message, **operations):
        before = self.snapshot()
        with self.assertRaisesRegex(apply_publication.PublicationError, message):
            if operations:
                self.publish(**operations)
            else:
                apply_publication.apply(self.root)
        self.assertEqual(self.snapshot(), before)

    def items(self, kind):
        document = json.loads((self.root / apply_publication.SPECS[kind]["file"]).read_text(encoding="utf-8"))
        key = apply_publication.SPECS[kind]["key"]
        return [item for group in document["groups"] for item in group[key]]

    def test_upsert_update_remove_and_sort(self):
        movie = self.entry("movies", 101, "新电影", 2)
        (self.root / "candidates" / "posters" / "movie_101.jpg").write_bytes(b"\xff\xd8\xffnew")
        updated_movie = {**self.movie, "score": 8.2}
        game = self.entry("games", 301, "新游戏", 1)
        result = self.publish(movies=[movie, updated_movie], games=[game], remove_games=["旧游戏"])
        self.assertEqual(result, apply_publication.Result(True, 2, 1, 1))
        self.assertEqual([item["title"] for item in self.items("movies")], ["新电影", "旧电影"])
        self.assertEqual(self.items("movies")[1]["score"], 8.2)
        self.assertEqual([item["title"] for item in self.items("games")], ["新游戏"])
        self.assertFalse((self.root / "candidates" / "posters" / "movie_101.jpg").exists())
        self.assertFalse((self.root / "img" / "game_300.jpg").exists())
        self.assertTrue((self.root / "img" / "movie_101.jpg").is_file())
        self.assertEqual(check_data.validate(self.root, False), [])

    def test_existing_movie_update_does_not_need_candidate(self):
        updated = {**self.movie, "score": 8.2}
        result = self.publish(movies=[updated])
        self.assertEqual(result, apply_publication.Result(True, 1, 0))
        self.assertEqual(self.items("movies")[0]["score"], 8.2)

    def test_same_manifest_is_idempotent(self):
        movie = self.entry("movies", 101, "新电影", 2)
        (self.root / "candidates" / "posters" / "movie_101.jpg").write_bytes(b"\xff\xd8\xffnew")
        self.publish(movies=[movie])
        before = self.snapshot()
        result = apply_publication.apply(self.root)
        self.assertEqual(result, apply_publication.Result(False, 0, 0))
        self.assertEqual(self.snapshot(), before)

    def test_missing_poster_rejects_without_formal_writes(self):
        self.assert_rejected("missing candidate poster", movies=[self.entry("movies", 101, "新电影", 2)])
        self.assertEqual([item["sid"] for item in self.items("movies")], ["100"])

    def test_duplicate_id_rejected(self):
        self.assert_rejected(
            "duplicate IDs",
            movies=[self.entry("movies", 101, "A", 2), self.entry("movies", 101, "B", 3)],
        )

    def test_outside_window_rejected(self):
        self.assert_rejected(
            "outside the current three-month window",
            games=[self.entry("games", 301, "Outside", 2, month=2, year=2027)],
        )

    def test_illegal_poster_path_rejected(self):
        movie = {**self.entry("movies", 101, "Bad Path", 2), "poster": "../outside.jpg"}
        self.assert_rejected("poster must be img/movie_101.jpg", movies=[movie])

    def test_malformed_json_rejected(self):
        self.manifest.write_text("{not json", encoding="utf-8")
        self.assert_rejected("invalid JSON")

    def test_invalid_complete_entry_rejected_without_writes(self):
        game = {**self.entry("games", 301, "Invalid", 2), "plats": []}
        self.assert_rejected("result failed calendar validation", games=[game])

    def test_untouched_entries_and_top_level_fields_stay_unchanged(self):
        before = copy.deepcopy(self.data["movies"])
        self.publish(games=[self.entry("games", 301, "新游戏", 2)])
        after = json.loads((self.root / "movies.json").read_text(encoding="utf-8"))
        self.assertEqual(after, before)
        games = json.loads((self.root / "releases.json").read_text(encoding="utf-8"))
        self.assertEqual(games["fetched_at"], "keep-me")
        self.assertEqual(games["updated"], "keep-me-too")
        self.assertEqual(games["source"], "unchanged")
        self.assertIn(self.game, self.items("games"))

    def test_remove_is_idempotent_and_cleans_unreferenced_images(self):
        (self.root / "img" / "tmdb-logo.svg").write_text("<svg/>", encoding="utf-8")
        result = self.publish(remove_movies=["100"])
        self.assertEqual(result, apply_publication.Result(True, 1, 0, 1))
        self.assertFalse((self.root / "img" / "movie_100.jpg").exists())
        self.assertTrue((self.root / "img" / "game_300.jpg").exists())
        self.assertTrue((self.root / "img" / "tmdb-logo.svg").exists())
        before = self.snapshot()
        self.assertEqual(apply_publication.apply(self.root), apply_publication.Result(False, 0, 0, 0))
        self.assertEqual(self.snapshot(), before)

    def test_cli_publication_cleans_obsolete_media_and_leftover_candidate_posters(self):
        (self.root / "img" / "movie_888.jpg").write_bytes(b"\xff\xd8\xffexpired")
        (self.root / "img" / "game_888.jpg").write_bytes(b"\xff\xd8\xffexpired")
        (self.root / "img" / "release-calendar-logo.svg").write_text("<svg/>", encoding="utf-8")
        (self.root / "candidates" / "posters" / "movie_999.jpg").write_bytes(b"\xff\xd8\xffunused")
        self.manifest.write_text(
            json.dumps({"version": 1, "games": {"upsert": [], "remove": []}, "movies": {"upsert": [], "remove": []}}),
            encoding="utf-8",
        )
        result = apply_publication.apply(self.root, clear_manifest=True)
        self.assertEqual(result, apply_publication.Result(True, 0, 0, 3))
        self.assertFalse((self.root / "img" / "movie_888.jpg").exists())
        self.assertFalse((self.root / "img" / "game_888.jpg").exists())
        self.assertFalse((self.root / "candidates" / "posters" / "movie_999.jpg").exists())
        self.assertTrue((self.root / "img" / "movie_100.jpg").exists())
        self.assertTrue((self.root / "img" / "game_300.jpg").exists())
        self.assertTrue((self.root / "img" / "release-calendar-logo.svg").exists())

    def test_successful_cli_style_application_clears_manifest(self):
        self.publish(games=[self.entry("games", 301, "新游戏", 2)])
        result = apply_publication.apply(self.root, clear_manifest=True)
        self.assertEqual(result, apply_publication.Result(True, 0, 0))
        cleared = json.loads(self.manifest.read_text(encoding="utf-8"))
        self.assertEqual(cleared, {
            "version": 1, "games": {"upsert": [], "remove": []}, "movies": {"upsert": [], "remove": []},
        })
        before = self.snapshot()
        self.assertEqual(apply_publication.apply(self.root, clear_manifest=True), apply_publication.Result(False, 0, 0))
        self.assertEqual(self.snapshot(), before)

    def test_game_rename_uses_remove_and_upsert(self):
        renamed = self.entry("games", 301, "新名字", 12)
        self.publish(games=[renamed], remove_games=["旧游戏"])
        self.assertEqual([item["title"] for item in self.items("games")], ["新名字"])

    def test_missing_base_rejected_when_changes_are_needed(self):
        self.assert_rejected("base is required", games=[self.entry("games", 301, "新游戏", 2)], base=None)

    def test_stale_base_rejected_without_writes(self):
        stale = {"releases_sha256": "0" * 64, "movies_sha256": "0" * 64}
        self.assert_rejected("base is stale", games=[self.entry("games", 301, "新游戏", 2)], base=stale)

    def test_same_manifest_is_idempotent_even_after_its_base_ages(self):
        self.publish(games=[self.entry("games", 301, "新游戏", 2)])
        before = self.snapshot()
        result = apply_publication.apply(self.root)
        self.assertEqual(result, apply_publication.Result(False, 0, 0))
        self.assertEqual(self.snapshot(), before)

    def test_refresh_base_preserves_operations_and_updates_hashes(self):
        game = self.entry("games", 301, "新游戏", 2)
        manifest = {
            "version": 1,
            "base": {"releases_sha256": "0" * 64, "movies_sha256": "0" * 64},
            "games": {"upsert": [game], "remove": []},
            "movies": {"upsert": [], "remove": []},
        }
        self.manifest.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
        base = refresh_publication_base.refresh(self.root, self.manifest)
        self.assertEqual(base, apply_publication.manifest_base(self.root))
        refreshed = json.loads(self.manifest.read_text(encoding="utf-8"))
        self.assertEqual(refreshed["games"]["upsert"], [game])
        self.assertEqual(refreshed["base"], base)

    def test_refresh_base_rejects_empty_manifest(self):
        self.manifest.write_text(json.dumps({
            "version": 1,
            "games": {"upsert": [], "remove": []},
            "movies": {"upsert": [], "remove": []},
        }), encoding="utf-8")
        with self.assertRaisesRegex(apply_publication.PublicationError, "no operations"):
            refresh_publication_base.refresh(self.root, self.manifest)


if __name__ == "__main__":
    unittest.main()
