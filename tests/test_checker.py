import json, pathlib, unittest, copy
from bbcovercheck_reference.__main__ import check, _css
ROOT=pathlib.Path(__file__).resolve().parents[1]
def case(k):
    return json.loads((ROOT/'fixtures'/f'n210_k{k}.json').read_text())
class CheckTests(unittest.TestCase):
    def test_210_10(self):
        x=check(case(10))
        self.assertEqual((x['n'],x['k'],x['distance_upper_bound']),(210,10,16))
        self.assertIsNone(x['distance_lower_bound'])
        self.assertTrue(x['witness']['valid'])
    def test_210_14(self):
        x=check(case(14))
        self.assertEqual((x['n'],x['k'],x['distance_upper_bound']),(210,14,12))
        self.assertIsNone(x['distance_lower_bound'])
    def test_corrupt_witness(self):
        f=case(10);f['witness']['indices'].pop()
        r=check(f)
        self.assertFalse(r['witness']['syndrome_zero'])
        self.assertIsNone(r['distance_upper_bound'])
    def test_stabilizer_is_not_logical(self):
        f=case(10);hx,_=_css(f['m'],f['A'],f['B'])
        f['witness']['indices']=[j for j in range(210) if hx[0]>>j&1]
        r=check(f)
        self.assertTrue(r['witness']['syndrome_zero'])
        self.assertFalse(r['witness']['outside_stabilizer'])
        self.assertIsNone(r['distance_upper_bound'])
    def test_z_witness_by_isometry(self):
        f=case(10);m=f['m']
        f['witness']['type']='Z'
        f['witness']['indices']=[(1-j//m)*m+(-(j%m))%m for j in f['witness']['indices']]
        self.assertTrue(check(f)['witness']['valid'])
    def test_wrong_dimension(self):
        f=case(14);f['expected_k']=12
        self.assertFalse(check(f)['expected_k_matches'])
    def test_duplicate_support(self):
        f=case(14);f['A']=[0,0,1]
        with self.assertRaises(ValueError):check(f)
    def test_out_of_range_index(self):
        f=case(14);f['witness']['indices'].append(210)
        with self.assertRaises(ValueError):check(f)
    def test_duplicate_witness_index(self):
        f=case(14);f['witness']['indices'].append(f['witness']['indices'][0])
        with self.assertRaises(ValueError):check(f)
    def test_invalid_type(self):
        f=case(14);f['m']=True
        with self.assertRaises(ValueError):check(f)
    def test_budget_guard(self):
        f=case(14);f['m']=10000
        with self.assertRaises(ValueError):check(f)
if __name__=='__main__':unittest.main()
