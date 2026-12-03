import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from family_registry import family_by_id
from openai_server import render_chat_minicpm5
from tools.gguf_import import minicpm5_config, tokenizer_files


class MiniCPM5Test(unittest.TestCase):
    def test_import_only_accepts_the_minicpm5_llama_variant(self):
        meta = {"general.basename": "MiniCPM5", "tokenizer.ggml.pre": "minicpm5",
                "llama.block_count": 42, "llama.embedding_length": 2048,
                "llama.feed_forward_length": 6144, "llama.attention.head_count": 16,
                "llama.attention.head_count_kv": 2, "llama.rope.freq_base": 5000000.0}
        tensors = {"token_embd.weight": {"dims": [2048, 130560]}, "output.weight": {}}
        config, layers = minicpm5_config(meta, tensors)
        self.assertIn(config["model_type"], family_by_id("qwen36").model_types)
        self.assertEqual(config["layer_types"], ["full_attention"] * layers)
        self.assertFalse(config["tie_word_embeddings"])
        self.assertEqual(config["rope_theta"], 5000000.0)
        with self.assertRaisesRegex(SystemExit, "MiniCPM5 only"):
            minicpm5_config(dict(meta, **{"tokenizer.ggml.pre": "llama-bpe"}), tensors)

    def test_importer_preserves_split_order_and_stop_tokens(self):
        tok, _, gen = tokenizer_files({"tokenizer.ggml.pre": "minicpm5",
                                       "tokenizer.ggml.tokens": ["<s>", "</s>", "<|im_end|>"],
                                       "tokenizer.ggml.eos_token_id": 1})
        first, second, byte_level = tok["pre_tokenizer"]["pretokenizers"]
        self.assertEqual(first["pattern"]["Regex"], r"\p{N}{1,3}")
        self.assertIn(r"|\p{N}+|", second["pattern"]["Regex"])
        self.assertFalse(byte_level["use_regex"])
        self.assertFalse(tok["model"].get("ignore_merges", False))
        self.assertEqual(gen["eos_token_id"], [1, 2])

    def test_text_chat_keeps_bos_whitespace_and_past_thoughts(self):
        messages = [{"role": "system", "content": " Breve. "},
                    {"role": "assistant", "reasoning_content": "\ncalcolo\n", "content": "12"},
                    {"role": "user", "content": "  Grazie."}]
        prompt = render_chat_minicpm5(messages, False)
        self.assertEqual(prompt, "<s><|im_start|>system\n Breve. <|im_end|>\n"
                         "<|im_start|>assistant\n<think>\ncalcolo\n</think>\n\n12<|im_end|>\n"
                         "<|im_start|>user\n  Grazie.<|im_end|>\n"
                         "<|im_start|>assistant\n<think>\n\n</think>\n\n")
        self.assertTrue(render_chat_minicpm5(messages, True).endswith("<|im_start|>assistant\n<think>\n"))

    @unittest.skipUnless(os.environ.get("MINICPM5_GGUF") and os.environ.get("MINICPM5_ENGINE"),
                         "requires the official MiniCPM5 GGUF and a built qwen36")
    def test_real_tokenizer_matches_llamacpp(self):
        sample = "Classe 20261203: un po' più di 1.234,56."
        expected = [2951, 17759, 242, 1734, 15631, 2985, 47, 497, 3275, 28,
                    24462, 27264, 1767, 242, 38, 35, 9143, 33, 2700, 35]
        with tempfile.TemporaryDirectory() as d:
            prompt = Path(d) / "prompt.txt"
            prompt.write_bytes(sample.encode("utf-8"))
            env = dict(os.environ, SNAP=os.environ["MINICPM5_GGUF"], TOK_ONLY="1")
            run = subprocess.run([os.environ["MINICPM5_ENGINE"], "1", "4", str(prompt)],
                                 env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual([int(token) for token in run.stdout.split()], expected)

    @unittest.skipUnless(os.environ.get("MINICPM5_GGUF") and os.environ.get("MINICPM5_ENGINE"),
                         "requires the official MiniCPM5 GGUF and a built qwen36")
    def test_real_cpu_generation_matches_llamacpp(self):
        # llama.cpp b12969, official Q4_K_M, CPU, context 1024, greedy decoding.
        prompt = [0, 130072, 8448, 220, 4306, 14587, 4492, 242, 44, 663, 242,
                  42, 52, 48546, 92115, 23773, 10940, 125543, 33, 9539, 5238, 740,
                  30049, 67871, 35, 130073, 220, 130072, 130071, 220, 8, 130063, 9, 130063]
        with tempfile.TemporaryDirectory() as d:
            reference = Path(d) / "reference.json"
            reference.write_text(json.dumps({"prompt_ids": prompt, "full_ids": prompt + [627, 130073]}),
                                 encoding="utf-8")
            env = dict(os.environ, SNAP=os.environ["MINICPM5_GGUF"], OMP_NUM_THREADS="4", COLI_METAL="0")
            run = subprocess.run([os.environ["MINICPM5_ENGINE"], "1", "4", str(reference)],
                                 env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertIn("Matching tokens: 2/2", run.stdout)


if __name__ == "__main__":
    unittest.main()
