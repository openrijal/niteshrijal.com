------------------------- MODULE ReaderMedia -------------------------
\* @spec WRITING-004
\* One enhanced same-origin GIF, a working canvas, and one modal.
\* Each browser event runs to completion. Network completion is optional.
VARIABLES inline, zoom, reduce, optedIn

Init == /\ inline = "loading"
        /\ zoom = "closed"
        /\ reduce \in BOOLEAN
        /\ optedIn = FALSE

Open == /\ zoom = "closed"
        /\ zoom' = inline
        /\ UNCHANGED <<inline, reduce, optedIn>>

Escape == /\ zoom # "closed"
          /\ zoom' = "closed"
          /\ UNCHANGED <<inline, reduce, optedIn>>

Sync(next) == /\ inline' = next
              /\ zoom' = IF zoom = "closed" THEN zoom ELSE next

Finish == /\ inline = "loading"
          /\ Sync(IF reduce THEN "paused" ELSE "playing")
          /\ UNCHANGED <<reduce, optedIn>>

Fail == /\ inline = "loading"
        /\ Sync("failed")
        /\ UNCHANGED <<reduce, optedIn>>

Ready == inline \in {"paused", "playing"}
Preference == /\ reduce' = ~reduce
              /\ optedIn' = FALSE
              /\ Sync(IF Ready THEN (IF reduce' THEN "paused" ELSE "playing") ELSE inline)

Toggle == /\ Ready /\ zoom = "closed"
          /\ Sync(IF inline = "playing" THEN "paused" ELSE "playing")
          /\ optedIn' = (inline = "paused")
          /\ UNCHANGED reduce

Next == Open \/ Escape \/ Finish \/ Fail \/ Preference \/ Toggle

\* CSS hides loading animations in reduced motion until Finish or Fail.
MustPause == Ready /\ reduce /\ ~optedIn
ReducedMotion == MustPause => inline = "paused"
ZoomMatches == zoom # "closed" => zoom = inline

NotPauseWitness == ~MustPause
NotZoomWitness == ~(zoom # "closed" /\ inline = "paused" /\ reduce)
======================================================================
