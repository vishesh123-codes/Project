from django.test import TestCase, Client
from django.urls import reverse
import io
import pandas as pd

class PhoneFileAPITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('process-phonefile')

    def test_process_small_csv(self):
        df = pd.DataFrame({'phone': ['+91 98765-43210', '9123456789', '123456', '(987)6543210', '9876543210']})
        csv_bytes = df.to_csv(index=False).encode('utf-8')
        resp = self.client.post(self.url, {'file': io.BytesIO(csv_bytes), 'column': 'phone'})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['total_valid_count'], 4)
        self.assertEqual(data['unique_valid_count'], 2)
        self.assertEqual(data['duplicate_valid_count'], 2)
