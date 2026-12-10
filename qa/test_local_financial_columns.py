"""Synthetic geometry only: current-column safety across adjacent tables."""
from pathlib import Path
import importlib.util
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('local',ROOT/'code/67_extract_local_table_columns.py')
local=importlib.util.module_from_spec(spec);spec.loader.exec_module(local)


def word(text,x,y,width=100):return dict(text=text,x=x,y=y,width=width,height=20)


class LocalColumns(unittest.TestCase):
    def test_missing_current_not_replaced_by_comparative(self):
        lines=[]
        for i in range(7):
            words=[word('Tra lai tien gui',100,100+40*i)]
            if i!=3:words.append(word('1.234.567',600,100+40*i))
            words.append(word('9.876.543',850,100+40*i))
            lines.append(dict(words=words))
        rows=local.local_rows(dict(image_width=1200,image_height=1700,lines=lines))
        self.assertEqual(len(rows),6)
        self.assertTrue(all(r['values'][0]==1234567 for r in rows))

    def test_lone_comparative_column_is_not_current(self):
        lines=[dict(words=[word('Tra lai tien gui',100,100+40*i),word('9.876.543',850,100+40*i)]) for i in range(7)]
        self.assertEqual(local.local_rows(dict(image_width=1200,image_height=1700,lines=lines)),[])

    def test_adjacent_tables_do_not_share_column_edges(self):
        lines=[]
        for i in range(6):
            lines.append(dict(words=[word('share count',100,50+30*i),word('4.000.000',550,50+30*i),word('5.000.000',800,50+30*i)]))
        for i in range(6):
            lines.append(dict(words=[word('Tra lai tien gui',100,700+30*i),word('1.234.567',620,700+30*i),word('2.345.678',900,700+30*i)]))
        rows=local.local_rows(dict(image_width=1200,image_height=1700,lines=lines))
        self.assertEqual(len(rows),6)
        self.assertTrue(all(r['values'][0]==1234567 for r in rows))


if __name__=='__main__':unittest.main()
