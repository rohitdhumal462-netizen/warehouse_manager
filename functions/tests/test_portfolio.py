import unittest
import json
from main import app

class TestPortfolioRoutes(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_unauthorized_access(self):
        """Test that secured routes return 401 when missing credentials."""
        response = self.app.get('/api/portfolio/me')
        self.assertEqual(response.status_code, 401)

if __name__ == '__main__':
    unittest.main()
