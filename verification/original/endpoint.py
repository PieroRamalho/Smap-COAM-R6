"""One-off, idempotent migration of archived SELECT indicators to the open upper endpoint."""
from pathlib import Path
import csv
from io import StringIO
def update(path):
    raw = path.read_bytes()
    rows = list(csv.reader(StringIO(raw.decode('utf-8'))))
    names = rows[0]
    if 'cover' not in names:
        return 0
    i,j = map(names.index,['cover','y'])
    hit = 0
    for row in rows[1:]:
        if row[i]=='True' and float(row[j])==1.:
            row[i]='False'
            hit+=1
    if hit:
        buf=StringIO(newline='')
        csv.writer(buf,lineterminator='\r\n' if b'\r\n' in raw else '\n').writerows(rows)
        assert raw.count(b'True')-buf.getvalue().count('True')==hit
        path.write_bytes(buf.getvalue().encode('utf-8'))
    return hit
if __name__=='__main__':
    for stem in ['micro','simulation']:
        base=Path(__file__).parent/stem
        n=sum(update(path) for path in base.glob('*/test.csv'))
        m=update(base/'test.csv')
        print(stem,n,m)
        assert n==m

