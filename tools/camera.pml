mtype = { nobody, A, B, C };
mtype holder = nobody;
bool wa, wb, wc;

inline lend() {
  if
  :: holder == nobody && wa -> holder = A; wa = false
  :: holder == nobody && wb -> holder = B; wb = false
  :: holder == nobody && wc && !wa && !wb ->
       holder = C; wc = false
  :: else -> skip
  fi
}

active proctype desk() {
  do
  :: atomic { holder != A && !wa -> wa = true; lend() }
  :: atomic { holder != B && !wb -> wb = true; lend() }
  :: atomic { holder != C && !wc -> wc = true; lend() }
  :: atomic { holder != nobody ->
       holder = nobody; lend() }
  od
}

ltl safe    { [] !(holder == C && wc) }
ltl served  { ([]<> (holder != A) && []<> (holder != B))
              -> [] (wc -> <> (holder == C)) }
