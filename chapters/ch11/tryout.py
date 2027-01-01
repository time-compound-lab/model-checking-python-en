# tryout.py
from buchi import *

f = U("p", "q")
for now, later in split([f]):
    print(sorted(now - {f}), "homework:", len(later))
