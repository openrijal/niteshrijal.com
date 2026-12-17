------------------------ MODULE JournalHistory ------------------------
EXTENDS Naturals
\* @spec JRN-004 WRITING-002
\* A selected, still-visible result. Two returns to the same history
\* entry. saved survives traversal, armed belongs to one restoration.
\* edited records user intent even if a faulty handler retains saved.
\* Reload ends the session. Move or Edit may precede the response or frame.
CONSTANT Fault
VARIABLES stage, visits, saved, armed, focus, choice, edited
vars == <<stage, visits, saved, armed, focus, choice, edited>>

Init == /\ stage = "directory" /\ visits = 0 /\ saved = FALSE /\ armed = FALSE
        /\ focus = "field" /\ choice = "none" /\ edited = FALSE

Open == /\ stage = "directory" /\ stage' = "article" /\ saved' = TRUE
        /\ focus' = "body" /\ UNCHANGED <<visits, armed, choice, edited>>

Back == /\ stage = "article" /\ visits < 2
        /\ stage' = "loading" /\ visits' = visits + 1
        /\ armed' = saved /\ choice' = "none"
        /\ focus' = IF saved THEN "body" ELSE "field"
        /\ UNCHANGED <<saved, edited>>

Receive == /\ stage = "loading" /\ stage' = "frame"
           /\ UNCHANGED <<visits, saved, armed, focus, choice, edited>>

Move == /\ stage \in {"loading", "frame"} /\ choice = "none"
        /\ focus' = "other" /\ choice' = "move"
        /\ UNCHANGED <<stage, visits, saved, armed, edited>>

Edit == /\ stage \in {"loading", "frame", "shown"} /\ choice # "edit"
        /\ focus' = "field" /\ choice' = "edit" /\ edited' = TRUE
        /\ saved' = (Fault = "CancelEdit" /\ saved) /\ armed' = FALSE
        /\ UNCHANGED <<stage, visits>>

Restore ==
    /\ stage = "frame" /\ stage' = "shown"
    /\ focus' = IF armed /\ saved /\ (focus = "body" \/ Fault = "RespectFocus")
                THEN "result" ELSE focus
    /\ saved' = (saved /\ Fault # "RestoreResult") /\ armed' = FALSE
    /\ UNCHANGED <<visits, choice, edited>>

Forward == /\ stage = "shown" /\ visits < 2 /\ stage' = "article"
           /\ focus' = "body" /\ UNCHANGED <<visits, saved, armed, choice, edited>>

Reload == /\ stage \in {"loading", "frame", "shown"} /\ stage' = "reloaded"
          /\ focus' = IF saved /\ Fault = "FreshReload" THEN "result" ELSE "field"
          /\ armed' = FALSE /\ UNCHANGED <<visits, saved, choice, edited>>

Leave == /\ stage = "shown" /\ visits = 2 /\ stage' = "complete"
         /\ UNCHANGED <<visits, saved, armed, focus, choice, edited>>
Done == /\ stage \in {"reloaded", "complete"}
        /\ UNCHANGED vars
Next == Open \/ Back \/ Edit \/ Move \/ Receive \/ Restore \/ Forward \/ Reload \/ Leave \/ Done

RestoreResult == stage = "shown" /\ choice = "none" /\ ~edited => focus = "result"
RespectFocus == stage = "shown" /\ choice = "move" => focus = "other"
CancelEdit == edited => ~saved /\ ~armed /\ focus # "result"
FreshReload == stage = "reloaded" => focus = "field" /\ ~armed

NotRestoreResult == ~(stage = "shown" /\ visits = 2 /\ ~edited /\ saved /\ choice = "none")
NotRespectFocus == ~(stage = "shown" /\ choice = "move" /\ saved)
NotCancelEdit == ~(stage = "shown" /\ edited /\ visits = 2 /\ choice = "none")
NotFreshReload == ~(stage = "reloaded" /\ saved /\ visits = 2)
NotTerminal == ~(stage = "complete" /\ ~edited)
=======================================================================
