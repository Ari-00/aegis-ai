import unittest
from unittest.mock import patch
from scripts import windows


class StartupTest(unittest.TestCase):
    def run_probe(self, *responses):
        with patch.object(windows, "local_request", side_effect=responses) as call:
            result = windows.check_model("qwen3:4b")
            options = call.call_args_list[0].args[1]["options"]
            self.assertEqual(options["num_ctx"], 4096)
            self.assertNotIn("num_gpu", options)
            return result

    def test_gpu(self):
        self.assertTrue(self.run_probe(dict(done=True, response="OK"),
            dict(models=[dict(name="qwen3:4b", size_vram=3000*1048576)])))

    def test_cpu(self):
        self.assertTrue(self.run_probe(dict(done=True, response="OK"),
            dict(models=[dict(model="qwen3:4b", size_vram=0)])))

    def test_no_stats(self):
        self.assertTrue(self.run_probe(dict(done=True, response="OK"), TimeoutError()))

    def test_failure(self):
        self.assertFalse(self.run_probe(TimeoutError()))
        self.assertFalse(self.run_probe(dict(done=True, response="")))
