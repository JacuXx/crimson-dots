import importlib.util
from pathlib import Path
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('privacy', REPO/'scripts/check_privacy.py')
privacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(privacy)


class PrivacyTests(unittest.TestCase):
    def test_repository_scan(self):
        self.assertEqual(privacy.scan(REPO), [])

    def test_private_path_and_key_are_detected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root/'example.txt').write_bytes(b'/' + b'home/' + b'example/config\n' + b'ghp_' + b'a'*40)
            reasons = {reason for _, reason in privacy.scan(root)}
            self.assertIn('ruta de usuario', reasons)
            self.assertIn('token GitHub', reasons)

    def test_local_cache_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root/'__pycache__').mkdir()
            (root/'__pycache__/local.pyc').write_bytes(b'not-public')
            self.assertTrue(privacy.scan(root))


if __name__ == '__main__':
    unittest.main()
