import sys
def rep(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, s.count(a), a[:60])
        s = s.replace(a, b)
    open(path, 'w').write(s)
