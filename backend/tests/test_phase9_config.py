import os
import unittest
from unittest.mock import patch

from app.config import get_settings


class ConfigTests(unittest.TestCase):
    def test_default_settings_are_local_dev_safe(self):
        with patch.dict(os.environ, {"NJIA_SKIP_DOTENV": "1"}, clear=True):
            settings = get_settings()
        self.assertEqual(settings.llm_provider, "mock")
        self.assertFalse(settings.gemini_configured)
        self.assertIn("http://127.0.0.1:5173", settings.allowed_origins)

    def test_settings_read_deployment_environment(self):
        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "gemini",
                "GEMINI_API_KEY": "secret-value",
                "GEMINI_MODEL": "gemini-2.5-flash-lite",
                "ALLOWED_ORIGINS": "https://njia.vercel.app, http://127.0.0.1:5173",
                "NJIA_VERSION": "9.0.0",
                "NJIA_SKIP_DOTENV": "1",
            },
            clear=True,
        ):
            settings = get_settings()
        self.assertEqual(settings.app_version, "9.0.0")
        self.assertEqual(settings.llm_provider, "gemini")
        self.assertTrue(settings.gemini_configured)
        self.assertEqual(settings.allowed_origins[0], "https://njia.vercel.app")


if __name__ == "__main__":
    unittest.main()
