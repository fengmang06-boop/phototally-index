from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from phototally_index import collect,load,write_index

class TestIndex(TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p=Path(temp.name)
        (self.p/'d').mkdir()
        (self.p/'a.jpg').write_bytes(b'abc')
        (self.p/'renamed.heic').write_bytes(b'abc')
        (self.p/'d'/'a.jpg').write_bytes(b'def')
        (self.p/'meta.json').write_text('{}')

    def test_rename_and_same_name_collision(self):
        records,n=collect(self.p)
        self.assertEqual((n,len(records)),(3,2))

    def test_index_has_no_filenames(self):
        records,_=collect(self.p)
        idx=self.p/'x.ptindex'
        write_index(records,idx)
        self.assertEqual(records,load(idx))
        self.assertNotIn('renamed',idx.read_text())
        with self.assertRaises(FileExistsError):
            write_index(records,idx)

    def test_empty_media(self):
        (self.p/'empty.mov').touch()
        with self.assertRaises(ValueError):
            collect(self.p)

    def test_invalid_index(self):
        with self.assertRaises(ValueError):
            load(self.p/'meta.json')
