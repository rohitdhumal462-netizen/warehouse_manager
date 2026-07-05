import unittest
import json
from main import app

class TestAuthRoutes(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_status_endpoint(self):
        """Test API health check status endpoint."""
        response = self.app.get('/api/status')
        data = json.loads(response.data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data['status'], 'active')

if __name__ == '__main__':
    unittest.main()
