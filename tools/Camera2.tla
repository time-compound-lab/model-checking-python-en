---- MODULE Camera2 ----
EXTENDS Naturals
VARIABLES holder, line, skips
vars == <<holder, line, skips>>
People == {"A", "B", "C"}
Members == {"A", "B"}

Pick(w) ==
  IF "C" \in w /\ skips >= 2 THEN {"C"}
  ELSE IF w \cap Members # {} THEN w \cap Members
  ELSE w

Lend(h, w) ==
  IF h = "-" /\ w # {}
  THEN \E p \in Pick(w) :
         /\ holder' = p
         /\ line' = w \ {p}
         /\ skips' = IF "C" \in w \ {p}
                     THEN skips + 1 ELSE 0
  ELSE holder' = h /\ line' = w /\ UNCHANGED skips

Ask(p) ==
  /\ p # holder /\ p \notin line
  /\ Lend(holder, line \cup {p})
Back == holder # "-" /\ Lend("-", line)

Init == holder = "-" /\ line = {} /\ skips = 0
Next == Back \/ \E p \in People : Ask(p)
Spec == Init /\ [][Next]_vars /\ WF_vars(Back)

Safe   == holder \notin line
Served == ("C" \in line) ~> (holder = "C")
====
