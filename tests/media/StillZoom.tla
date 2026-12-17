------------------------- MODULE StillZoom -------------------------
\* @spec WRITING-004
\* Two successive openings with a decoded inline still, one modal, and
\* fresh preview nodes. A closed request may still settle, in any order.
EXTENDS Naturals
VARIABLES last, active, pending, loaded, owner, detail

Init == /\ last = 0 /\ active = 0
        /\ pending = {} /\ loaded = {}
        /\ owner = 0 /\ detail = FALSE

Open == /\ active = 0 /\ last < 2
        /\ last' = last + 1
        /\ active' = last' /\ owner' = last'
        /\ pending' = pending \cup {last'}
        /\ detail' = FALSE /\ UNCHANGED loaded

Close == /\ active # 0
         /\ active' = 0 /\ owner' = 0 /\ detail' = FALSE
         /\ UNCHANGED <<last, pending, loaded>>

\* replaceWith can only affect a still-attached preview.
Settle(id, success) ==
    /\ pending' = pending \ {id}
    /\ loaded' = IF success THEN loaded \cup {id} ELSE loaded
    /\ IF success /\ active = id
       THEN /\ owner' = id /\ detail' = TRUE
       ELSE UNCHANGED <<owner, detail>>
    /\ UNCHANGED <<last, active>>

Done == /\ last = 2 /\ active = 0 /\ pending = {}
        /\ UNCHANGED <<last, active, pending, loaded, owner, detail>>

Next == Open \/ Close \/ Done \/ (\E id \in pending, success \in BOOLEAN : Settle(id, success))

CurrentImage == active # 0 => owner = active
KeepPreview == (active # 0 /\ active \notin loaded) => ~detail
Upgrade == active \in loaded => detail

NotCurrentWitness == ~(active = 2 /\ 1 \in loaded /\ 2 \in pending)
NotPreviewWitness == ~(active = 1 /\ pending = {} /\ loaded = {})
NotUpgradeWitness == ~(active = 2 /\ 2 \in loaded /\ 1 \in pending)
======================================================================
