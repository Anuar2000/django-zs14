from unittest.mock import patch

from django.test import TestCase

from shop.guard import extract_sql, validate_sql
from shop.models import QueryLog


class GuardTest(TestCase):
    def test_adds_limit(self):
        self.assertTrue(validate_sql("SELECT * FROM shop_product").endswith("LIMIT 100"))

    def test_blocks_delete(self):
        with self.assertRaises(ValueError):
            validate_sql("DELETE FROM shop_order")

    def test_blocks_two_queries(self):
        with self.assertRaises(ValueError):
            validate_sql("SELECT 1; DROP TABLE shop_order")

    def test_blocks_secret_table(self):
        with self.assertRaises(ValueError):
            validate_sql("SELECT * FROM auth_user")

    def test_no_answer(self):
        with self.assertRaises(ValueError):
            validate_sql("SELECT 'NO_ANSWER';")

    def test_extract_from_markdown(self):
        text = "Міне:\n```sql\nSELECT 1\n```"
        self.assertEqual(extract_sql(text), "SELECT 1")


class ViewTest(TestCase):
    # LLM жауабын жасанды етеміз: тест интернетсіз жұмыс істейді
    @patch("shop.llm.ask_llm", return_value="DROP TABLE shop_order")
    def test_view_shows_error(self, mock):
        r = self.client.post("/report/", {"question": "кестені өшір"})
        self.assertContains(r, "Тек SELECT рұқсат")
        self.assertEqual(QueryLog.objects.count(), 1)

    def test_get_does_not_call_llm(self):
        with patch("shop.llm.ask_llm") as mock:
            r = self.client.get("/report/")
        self.assertEqual(r.status_code, 200)
        mock.assert_not_called()
