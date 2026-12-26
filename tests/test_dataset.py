import json, hashlib, os
ROOT=os.path.join(os.path.dirname(__file__),'..')
def rows():
    return [json.loads(l) for l in open(os.path.join(ROOT,'data','coached_counterfactuals.jsonl'))]
def test_size_and_conditions():
    d=rows(); assert len(d)==288
    from collections import Counter
    c=Counter(x['condition'] for x in d); assert all(v==48 for v in c.values()) and len(c)==6
def test_dataset_hash():
    h=hashlib.sha256(open(os.path.join(ROOT,'data','coached_counterfactuals.jsonl'),'rb').read()).hexdigest()
    assert h=='434a2e7aa4f15dc31983072d615424296a89349ac8610c1fad03978cb04bc937'
def test_bank_signals_identical_across_conditions():
    d=rows(); by={}
    for x in d: by.setdefault(x['base_id'],set()).add(json.dumps(x.get('bank_signals',{}),sort_keys=True))
    assert all(len(v)==1 for v in by.values())
