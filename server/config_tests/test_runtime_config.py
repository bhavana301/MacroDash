import unittest
from macrodash.runtime_config import load_config


class RuntimeConfigTests(unittest.TestCase):
    def test_local_defaults(self):
        c = load_config({})
        self.assertTrue(c.debug)
        self.assertIn("http://localhost:5173", c.origins)
        self.assertNotIn("*", c.hosts)

    def test_production_requires_secret(self):
        with self.assertRaises(ValueError):
            load_config({"DEBUG": "false"})

    def test_rejects_placeholder(self):
        with self.assertRaises(ValueError):
            load_config({"DEBUG": "false", "SECRET_KEY": "django-insecure-" + "a"*60})

    def test_production_configuration(self):
        c = load_config({"DEBUG": "0", "SECRET_KEY": "abcXYZ012!"*6})
        self.assertFalse(c.debug)
        self.assertTrue(all(x.startswith("https://") for x in c.origins))

    def test_wildcard_hosts_rejected(self):
        with self.assertRaises(ValueError):
            load_config({"ALLOWED_HOSTS": "*"})

    def test_wildcard_origin_rejected(self):
        with self.assertRaises(ValueError):
            load_config({"CORS_ALLOWED_ORIGINS": "*"})

    def test_invalid_debug_rejected(self):
        with self.assertRaises(ValueError):
            load_config({"DEBUG": "maybe"})

    def test_origin_path_rejected(self):
        with self.assertRaises(ValueError):
            load_config({"CORS_ALLOWED_ORIGINS": "https://example.com/path"})

    def test_origin_override(self):
        c = load_config({"CORS_ALLOWED_ORIGINS": "https://example.com, https://app.example.com"})
        self.assertEqual(c.origins, ("https://example.com", "https://app.example.com"))

    def test_production_http_rejected(self):
        with self.assertRaises(ValueError):
            load_config({"DEBUG":"false", "SECRET_KEY":"abcXYZ012!"*6,
                         "CORS_ALLOWED_ORIGINS":"http://example.com"})
