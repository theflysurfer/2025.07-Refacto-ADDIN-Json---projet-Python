import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Ajouter le répertoire parent au PATH pour les imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from api_data_transformer import APIDataTransformer
import pandas as pd

class TestAPIDataTransformer(unittest.TestCase):
    """Tests unitaires pour APIDataTransformer"""
    
    def setUp(self):
        """Configuration avant chaque test"""
        self.api_key = "test_api_key"
        self.transformer = APIDataTransformer(self.api_key)
    
    def test_init(self):
        """Test d'initialisation"""
        self.assertEqual(self.transformer.api_key, self.api_key)
        self.assertIsNotNone(self.transformer.session)
        
    @patch('api_data_transformer.requests.Session.get')
    def test_fetch_matching_matrix_success(self, mock_get):
        """Test récupération matrice - succès"""
        mock_response = MagicMock()
        mock_response.json.return_value = {"test": "data"}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.transformer.fetch_matching_matrix(6)
        
        self.assertEqual(result, {"test": "data"})
        mock_get.assert_called_once()
    
    def test_transform_matrix_data_empty(self):
        """Test transformation données vides"""
        result = self.transformer.transform_matrix_data({})
        self.assertTrue(result.empty)
    
    def test_transform_matrix_data_dict(self):
        """Test transformation dictionnaire"""
        test_data = {"data": [{"col1": "val1", "col2": "val2"}]}
        result = self.transformer.transform_matrix_data(test_data)
        
        self.assertFalse(result.empty)
        self.assertEqual(result.shape[0], 1)
        self.assertIn("col1", result.columns)

if __name__ == '__main__':
    unittest.main()
