"""Regression tests for game-candidate fallback and source health."""
from datetime import date
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import check_candidates
import monthly_prep


def row(appid, title, released):
    return (
        f'<a href="https://store.steampowered.com/app/{appid}/" data-ds-appid="{appid}">'
        f'<div class="search_name"><span class="title">{title}</span></div>'
        f'<div class="search_released responsive_secondrow">{released}</div></a>'
    )


class GameCandidateTests(unittest.TestCase):
    def test_steam_rows_parse_official_listing(self):
        rows = monthly_prep.steam_rows(row("100", "Example &amp; Test", "Dec 14, 2026"))
        self.assertEqual(rows, [{"appid": "100", "title": "Example & Test", "released": date(2026, 12, 14)}])

    def test_steam_rows_skip_undated_entries(self):
        self.assertEqual(monthly_prep.steam_rows(row("100", "Undated", "Coming soon")), [])

    def test_gameinformer_rows_include_playstation_and_nintendo(self):
        page = (
            '<span class="calendar_entry"><a href="/product/metroid-ravenous">Metroid Ravenous</a>'
            '(<em>Switch 2</em>) – <time datetime="2027-01-28T12:00:00Z">January 28</time></span>'
            '<span class="calendar_entry"><a href="/product/until-dawn-2">Until Dawn 2</a>'
            '(<em>PlayStation 5</em>) – <time datetime="2027-01-28T12:00:00Z">January 28</time></span>'
        )
        rows = monthly_prep.gameinformer_rows(page)
        self.assertEqual([row["platforms"] for row in rows], ["Switch 2", "PlayStation 5"])
        self.assertEqual(rows[0]["released"].isoformat(), "2027-01-28")

    def test_gameinformer_collection_keeps_cross_platform_candidates(self):
        page = (
            '<span class="calendar_entry"><a href="/product/fateextra-record">Fate/Extra Record</a>'
            '(<em>PlayStation 5, PlayStation 4, Switch, PC</em>) – '
            '<time datetime="2027-01-28T12:00:00Z">January 28</time></span>'
        )
        with patch.object(monthly_prep, "fetch", return_value=page):
            result = monthly_prep.collect_gameinformer_games([(2027, 1)], [])
        self.assertEqual(result[0]["source"], "gameinformer")
        self.assertIn("PlayStation 5", result[0]["platforms"])
        self.assertIn("Switch", result[0]["platforms"])

    def test_steam_collection_filters_window_and_stops_after_it(self):
        page = row("100", "Current", "Dec 14, 2026") + row("101", "Later", "Feb 1, 2027")
        with patch.object(monthly_prep, "fetch", return_value=page):
            result = monthly_prep.collect_steam_games([(2026, 12), (2027, 1)], [])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["steam_appid"], "100")
        self.assertEqual(result[0]["source"], "steam")

    def test_wikipedia_failure_uses_steam_fallback(self):
        candidate = {"year": 2026, "month": 12, "day": 14, "title": "Fallback"}
        with patch.object(monthly_prep, "wiki_rows", side_effect=HTTPError("url", 429, "limited", {}, None)), \
                patch.object(monthly_prep, "collect_steam_games", return_value=[candidate]) as fallback, \
                patch.object(monthly_prep, "collect_gameinformer_games", return_value=[]):
            games, status = monthly_prep.collect_games([(2026, 12)], [])
        self.assertEqual(games, [candidate])
        self.assertTrue(status["fallback_used"])
        fallback.assert_called_once()

    def test_wikipedia_candidates_do_not_call_fallback(self):
        wiki = [{"cells": ["Dec 14", "Example", "PC", "New", "RPG", "Dev", "Publisher"]}]
        with patch.object(monthly_prep, "wiki_rows", return_value=wiki), \
                patch.object(monthly_prep, "collect_steam_games") as fallback, \
                patch.object(monthly_prep, "collect_gameinformer_games") as gameinformer:
            games, status = monthly_prep.collect_games([(2026, 12)], [])
        self.assertEqual(games[0]["title"], "Example")
        self.assertFalse(status["fallback_used"])
        fallback.assert_not_called()
        gameinformer.assert_not_called()

    def test_partial_wikipedia_failure_merges_steam_candidates(self):
        wiki = [{"cells": ["Dec 14", "Existing", "PC", "New", "RPG", "Dev", "Publisher"]}]
        fallback_candidate = {"year": 2027, "month": 1, "day": 15, "title": "Fallback"}

        def fake_wiki(title):
            if "2027" in title:
                raise HTTPError("url", 429, "limited", {}, None)
            return wiki

        with patch.object(monthly_prep, "wiki_rows", side_effect=fake_wiki), \
                patch.object(monthly_prep, "collect_steam_games", return_value=[fallback_candidate]), \
                patch.object(monthly_prep, "collect_gameinformer_games", return_value=[]):
            games, status = monthly_prep.collect_games([(2026, 12), (2027, 1)], [])
        self.assertEqual([game["title"] for game in games], ["Existing", "Fallback"])
        self.assertEqual(status["fallback_years"], [2027])

    def test_empty_after_both_source_failures_is_fatal(self):
        snapshot = {"games": [], "errors": ["wikipedia games 2026: 429", "steam upcoming: failed"]}
        self.assertIn("game candidates are empty", check_candidates.candidate_errors(snapshot)[0])

    def test_empty_without_game_source_failure_is_not_fatal(self):
        snapshot = {"games": [], "errors": ["douban movie 100: HTTP 404"]}
        self.assertEqual(check_candidates.candidate_errors(snapshot), [])

    def test_matching_manual_review_explains_empty_snapshot(self):
        snapshot = {"run_id": 123, "games": [], "errors": ["wikipedia games 2026: 429"]}
        review = {"preparation_run": 123, "games": [{"title": "Reviewed"}]}
        self.assertEqual(check_candidates.candidate_errors(snapshot, review), [])
        self.assertIn("manually reviewed", check_candidates.candidate_warnings(snapshot, review)[0])

    def test_older_review_does_not_mask_new_failure(self):
        snapshot = {"run_id": 456, "games": [], "errors": ["wikipedia games 2026: 429"]}
        review = {"preparation_run": 123, "games": [{"title": "Reviewed"}]}
        self.assertTrue(check_candidates.candidate_errors(snapshot, review))

    def test_successful_fallback_has_visible_warning(self):
        snapshot = {
            "games": [{"title": "Fallback"}],
            "source_status": {"games": {"fallback_used": True}},
        }
        self.assertIn("candidate list", check_candidates.candidate_warnings(snapshot)[0])

    def test_review_audit_requires_sources_and_reasons(self):
        review = {
            "version": 1,
            "window": [{}, {}, {}],
            "games": [{"title": "Example", "decision": "add", "sources": [], "reason": ""}],
            "excluded": [],
            "movies": {"decision": "unchanged"},
        }
        errors = check_candidates.review_errors(review)
        self.assertTrue(any("requires a source" in error for error in errors))
        self.assertTrue(any("reason is required" in error for error in errors))

    def test_review_audit_accepts_deferral_without_source(self):
        review = {
            "version": 1,
            "window": [{}, {}, {}],
            "games": [],
            "excluded": [{"title": "Pending", "decision": "defer", "sources": [], "reason": "User decision pending"}],
            "movies": {"decision": "unchanged"},
        }
        self.assertEqual(check_candidates.review_errors(review), [])


if __name__ == "__main__":
    unittest.main()
