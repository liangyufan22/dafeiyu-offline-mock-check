import unittest
import dafeiyu_offline_mock_check as mod


class OfflineMockCheckTest(unittest.TestCase):
    def test_check_missing_fields(self):
        r = mod.check_config({})
        self.assertFalse(r.ok)
        self.assertTrue(any("DEEPSEEK_API_KEY" in i for i in r.issues))

    def test_check_valid(self):
        env = {"DEEPSEEK_API_KEY": "sk-" + "x" * 20, "QQBOT_ACCESS_TOKEN": "tok", "QQBOT_WEBHOOK_SECRET": "sec",
               "QQBOT_OWNER_QQ": "1", "QQBOT_DASHBOARD_TOKEN": "strong-token-123"}
        r = mod.check_config(env)
        self.assertTrue(r.ok)
        self.assertEqual(r.issues, [])

    def test_mock_bot(self):
        b = mod.OfflineMockBot()
        self.assertIn("大肥鱼", b.reply("你是谁"))
        self.assertIn("mock", b.reply("随便说点什么"))


if __name__ == "__main__":
    unittest.main()
