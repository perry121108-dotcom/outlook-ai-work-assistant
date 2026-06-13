from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProjectHealthTests(unittest.TestCase):
    def test_root_requirements_include_runtime_imports(self):
        requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()

        self.assertIn("msal", requirements)
        self.assertIn("requests", requirements)
        self.assertIn("pytest", requirements)

    def test_sensitive_local_files_are_gitignored(self):
        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")

        self.assertIn("config.json", gitignore)
        self.assertIn("token_cache.bin", gitignore)
        self.assertIn("__pycache__/", gitignore)
        self.assertIn("data/", gitignore)
        self.assertIn("logs/", gitignore)

    def test_setup_login_entrypoint_exists(self):
        setup_login = ROOT / "setup_login.py"

        self.assertTrue(setup_login.exists())

    def test_auth_module_imports_without_msal_installed(self):
        import assistant.auth

        self.assertTrue(callable(assistant.auth.load_config))

    def test_example_config_is_valid_json(self):
        import json

        example_config = ROOT / "config.example.json"
        data = json.loads(example_config.read_text(encoding="utf-8"))

        self.assertIn("azure", data)
        self.assertIn("settings", data)
        self.assertIn("categories", data)

    def test_env_example_documents_openai_settings_without_real_secret(self):
        env_example = (ROOT / ".env.example").read_text(encoding="utf-8")

        self.assertIn("OPENAI_API_KEY=", env_example)
        self.assertIn("OPENAI_MODEL=", env_example)
        self.assertNotIn("sk-", env_example)


if __name__ == "__main__":
    unittest.main()
