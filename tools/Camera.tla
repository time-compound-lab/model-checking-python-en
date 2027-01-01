---- MODULE Camera ----
VARIABLES holder, line
vars == <<holder, line>>
People == {"A", "B", "C"}
Members == {"A", "B"}

Pick(w) == IF w \cap Members # {}
           THEN w \cap Members ELSE w

Lend(h, w) ==
  IF h = "-" /\ w # {}
  THEN \E p \in Pick(w) :
         holder' = p /\ line' = w \ {p}
  ELSE holder' = h /\ line' = w

Ask(p) ==
  /\ p # holder /\ p \notin line
  /\ Lend(holder, line \cup {p})
Back == holder # "-" /\ Lend("-", line)

Init == holder = "-" /\ line = {}
Next == Back \/ \E p \in People : Ask(p)
Spec == Init /\ [][Next]_vars /\ WF_vars(Back)

Safe   == holder \notin line
Served == ("C" \in line) ~> (holder = "C")
====
