"""Synthetic geometry tests only; no fixture is written to research data."""
from pathlib import Path
import importlib.util
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('locate', ROOT / 'code/54_locate_statement_values.py')
locate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(locate)


def word(text, x, y, width=100):
    return dict(text=text, x=x, y=y, width=width, height=20)


class TableExtractionTests(unittest.TestCase):
    def test_missing_current_never_becomes_comparative(self):
        lines = []
        for i in range(5):
            words = [word(f'label{i}', 100, 100+i*40)]
            if i != 2:
                words.append(word('1.234.567', 600, 100+i*40))
            words.append(word('9.876.543', 850, 100+i*40))
            lines.append(dict(text='', words=words))
        rows = locate.table_rows(dict(image_width=1200, image_height=1700, lines=lines))
        self.assertEqual(len(rows), 4)
        self.assertNotIn('label2', [r['label'] for r in rows])
        self.assertTrue(all(r['values'][0] == 1234567 for r in rows))

    def test_reported_small_amount_does_not_define_a_note_column(self):
        lines = []
        for i, value in enumerate(['1.234.567', '2.345.678', '3.456.789', '85']):
            # Numeric values are right-aligned, including small nonterm savings.
            width = 20 if value == '85' else 100
            words = [word(f'label{i}', 100, 100+i*40),
                     word(value, 700-width, 100+i*40, width),
                     word('9.876.543', 850, 100+i*40)]
            lines.append(dict(text='', words=words))
        rows = locate.table_rows(dict(image_width=1200, image_height=1700, lines=lines))
        self.assertEqual(rows[-1]['values'][0], 85)

    def test_no_numeric_glyph_guessing(self):
        self.assertIsNone(locate.number('1.OOO.000'))
        self.assertIsNone(locate.number('1.23'))
        self.assertEqual(locate.number('(1.234.567)'), -1234567)
        self.assertEqual(locate.number('85'), 85)

    def test_nonterm_savings_and_fx_terms_stay_distinct(self):
        self.assertEqual(locate.classify('Tien gui tiet kiem KKH bang VND'), 'nonterm_savings_vnd')
        self.assertEqual(locate.classify('Tien gui tiet kiem c6 ky han bang ngoai te'), 'term_savings_fx')
        self.assertEqual(locate.classify('Tien gui co ky han bang ngoai te'), 'term_deposits_fx')


if __name__ == '__main__':
    unittest.main()
