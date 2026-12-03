import contextlib
from dataclasses import replace
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import setup_catalog
import setup_flow
import openai_server

GIB = 1 << 30


class SchoolProfileTests(unittest.TestCase):
    def setUp(self):
        profile = mock.patch.dict(os.environ, {"COLI_SCHOOL_8GB": "1"})
        profile.start()
        self.addCleanup(profile.stop)

    def test_only_school_models_even_on_large_pc(self):
        with mock.patch.dict(os.environ, {"COLI_SETUP_CATALOG": "/unused/overlay.json"}):
            entries = setup_catalog.catalog()
        self.assertEqual({e.id for e in entries if e.school_category == "tiny"},
                         {"qwen3-0.6b-q8", "lfm3-2b-q4", "lfm3-1.7b-qad-q4", "qwen3.5-2b-q4",
                          "minicpm5-2b-q4"})
        self.assertEqual({e.id for e in entries if e.school_category == "small"},
                         {"qwen3.5-4b-q4", "qwen3-4b-2507-q4"})
        for entry in entries:
            self.assertRegex(entry.school_sha256, r"^[0-9a-f]{64}$")
            self.assertEqual(sum(f.endswith(".gguf") for f in entry.include), 1)
            self.assertFalse(any(f.lower().startswith(("mmproj", "mtp")) for f in entry.include))
        with self.assertRaises(KeyError):
            setup_catalog.by_id("qwen36-35b")
        self.assertEqual(setup_catalog.school_budget({"total": 64 * GIB, "available": 40 * GIB}), 5 * GIB)

    def test_list_accounts_for_memory_used_by_windows(self):
        with mock.patch.object(setup_flow.setup_hw, "detect", return_value={
                "memory": {"total": 8 * GIB, "available": 3 * GIB}, "os": {}}), \
                mock.patch.object(setup_flow.setup_hw, "disk_free", return_value=40 * GIB), \
                mock.patch.object(setup_flow, "load_config", return_value=None):
            from argparse import Namespace
            args = Namespace(pick=None, model_dir=None, reconfigure=False, list=True,
                             yes=True, json=True, dir=None, no_gpu=False, backend=None)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(setup_flow.cmd_setup(args), 0)
        rows = {r["id"]: r for r in json.loads(output.getvalue())}
        self.assertTrue(rows["qwen3-0.6b-q8"]["recommended"])
        self.assertTrue(all(r["status"] == "needs-ram" for r in rows.values()
                            if r["id"] != "qwen3-0.6b-q8"))

    def test_prefers_highest_ranked_tiny_and_small_requires_real_headroom(self):
        def rows(available):
            return {r["entry"].id: r for r in setup_catalog.recommend(
                8 * GIB, 40 * GIB, fit={"ram_avail": available * GIB})}
        ordinary = rows(4)
        self.assertTrue(ordinary["lfm3-1.7b-qad-q4"]["recommended"])
        self.assertTrue(ordinary["qwen3.5-2b-q4"]["fits"])
        self.assertTrue(ordinary["minicpm5-2b-q4"]["fits"])
        self.assertFalse(rows(3)["minicpm5-2b-q4"]["fits"])
        for model in ("qwen3-4b-2507-q4", "qwen3.5-4b-q4"):
            self.assertFalse(ordinary[model]["fits"])
            self.assertTrue(rows(5)[model]["fits"])

    def test_explicit_selection_cannot_skip_ram_check(self):
        rows = setup_catalog.recommend(8 * GIB, 40 * GIB, fit={"ram_avail": 0})
        with self.assertRaisesRegex(setup_flow.SetupError, "budget disponibile"):
            setup_flow.choose_model(setup_flow.UI(False), rows, wanted="qwen3-0.6b-q8")

    def test_start_rechecks_ram_and_rejects_legacy_configuration(self):
        with mock.patch.object(setup_flow, "server_status", return_value={"state": "stopped"}), \
                mock.patch.object(setup_flow.setup_hw, "detect_memory",
                                  return_value={"total": 8 * GIB, "available": 2 * GIB}), \
                mock.patch.object(setup_flow.subprocess, "Popen") as launch:
            with self.assertRaisesRegex(setup_flow.SetupError, "fuori|esterna"):
                setup_flow.start_server({})
            with self.assertRaisesRegex(setup_flow.SetupError, "budget disponibile"):
                setup_flow.start_server({"school_model": "qwen3-0.6b-q8"})
        launch.assert_not_called()

    def test_start_uses_cpu_and_a_single_bounded_session(self):
        cfg = {"school_model": "qwen3-0.6b-q8", "launcher": "old-release-launcher",
               "engine": "qwen36.exe", "backend": "cpu", "family": "qwen36",
               "args": ["web", "--ctx", "1024", "--auto-tier"], "port": 8000, "urls": {}}
        with mock.patch.object(setup_flow, "server_status", return_value={"state": "stopped"}), \
                mock.patch.object(setup_flow.setup_hw, "detect_memory",
                                  return_value={"total": 8 * GIB, "available": 3 * GIB}), \
                mock.patch.object(setup_flow, "port_free", return_value=True), \
                mock.patch.object(setup_flow, "note_foreground_start"), \
                mock.patch.object(setup_flow.subprocess, "Popen") as launch:
            setup_flow.start_server(cfg, open_browser=False, out=lambda _: None)
        cmd = launch.call_args.args[0]
        self.assertEqual(cmd[1], setup_flow.launcher_in(setup_flow.HERE))
        self.assertNotIn("--auto-tier", cmd)
        for flag, value in (("--gpu", "none"), ("--cap", "1"), ("--kv-slots", "1"),
                            ("--ngen", "128"), ("--model-id", cfg["school_model"])):
            self.assertEqual(cmd[cmd.index(flag) + 1], value)
        self.assertEqual(launch.call_args.kwargs["env"]["COLI_ENGINE"], "qwen36.exe")

    def test_existing_process_for_another_model_is_not_reported_ready(self):
        cfg = {"school_model": "qwen3-0.6b-q8", "port": 8000, "model_dir": "current-model"}
        with mock.patch.object(setup_flow, "server_status", return_value={"state": "ready", "pid": 42}), \
                mock.patch("builtins.open", mock.mock_open(read_data="42 previous-model\n")):
            with self.assertRaisesRegex(setup_flow.SetupError, "altro modello"):
                setup_flow.start_server(cfg, background=True)

    def test_gateway_defaults_to_visible_text_for_lfm3(self):
        with mock.patch.object(openai_server, "chat_flavor", return_value="lfm3"):
            self.assertIsNone(openai_server.default_reasoning_effort())
            with mock.patch.dict(os.environ, {"COLI_SCHOOL_8GB": "0"}):
                self.assertEqual(openai_server.default_reasoning_effort(), "high")

    def test_minicpm5_checks_engine_before_using_the_weights(self):
        cfg = {"school_model": "minicpm5-2b-q4", "engine": "old.exe", "port": 8000}
        with mock.patch.object(setup_flow, "_supports_minicpm5", return_value=False), \
                mock.patch.object(setup_flow, "server_status") as status:
            with self.assertRaisesRegex(setup_flow.SetupError, "motore qwen36 aggiornato"):
                setup_flow.start_server(cfg)
        status.assert_not_called()

    def test_local_import_identifies_the_weights_and_requires_text_only(self):
        sample = b"example GGUF bytes"
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "renamed.gguf").write_bytes(sample)
            link = folder / "gguf.json"
            link.write_text(json.dumps({"gguf": "renamed.gguf"}), encoding="utf-8")
            entry = replace(setup_catalog.SCHOOL_CATALOG[0],
                            school_sha256=hashlib.sha256(sample).hexdigest())
            with mock.patch.object(setup_catalog, "SCHOOL_CATALOG", (entry,)):
                self.assertEqual(setup_flow.school_local_model(folder), entry)
                link.write_text(json.dumps({"gguf": "renamed.gguf", "mmproj": "vision.gguf"}), encoding="utf-8")
                with self.assertRaisesRegex(setup_flow.SetupError, "solo modello testuale"):
                    setup_flow.school_local_model(folder)


if __name__ == "__main__":
    unittest.main()
