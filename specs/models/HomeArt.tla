------------------------------ MODULE HomeArt ------------------------------
\* @spec specs/journal-projects.md#featured-projects
\* One synchronous show() per input. A cold Back can restore any saved id.
\* Products with one or more lazy images share one representative slide.
VARIABLES phase, slides, first, current, saved, hidden, dark

All == {"books", "editor", "terminal", "product"}
Init ==
    /\ phase \in {"native", "pending"}
    /\ slides \in {All, All \ {"books"}}
    /\ first = IF "books" \in slides THEN "books" ELSE "editor"
    /\ current = first
    /\ saved \in All \cup {"none"}
    /\ hidden = {}
    /\ dark \in BOOLEAN

Show(id) ==
    /\ phase' = "ready"
    /\ current' = id
    /\ hidden' = slides \ {id}
    /\ saved' = IF current = id THEN saved ELSE id
    /\ UNCHANGED <<slides, first, dark>>

Restore == IF saved \in slides THEN saved ELSE first
Enhance == phase = "pending" /\ Show(Restore)
Blocked ==
    /\ phase = "pending"
    /\ phase' = "fallback"
    /\ UNCHANGED <<slides, first, current, saved, hidden, dark>>
Select == phase = "ready" /\ \E id \in slides : Show(id)
Theme ==
    /\ dark' = ~dark
    /\ UNCHANGED <<phase, slides, first, current, saved, hidden>>
Next == Enhance \/ Blocked \/ Select \/ Theme

\* Model CSS eligibility, not completion or cancellation of in-flight requests.
Art(id) == CASE id = "books" -> {"left", "right", "middle"}
             [] id = "editor" -> IF dark THEN {"night"} ELSE {"day"}
             [] id = "terminal" -> {}
             [] OTHER -> {"product"}
Rendered == IF phase = "pending" THEN {first} ELSE slides \ hidden
Eligible == UNION {Art(id) : id \in Rendered}
Priority == IF first = "books" THEN {"right"} ELSE {}

FirstPaint == phase = "pending" => Eligible = Art(first) /\ Priority \subseteq Eligible
OnlyCover == Priority = (IF "books" \in slides THEN {"right"} ELSE {})
ActiveArt == phase = "ready" => Eligible = Art(current) /\ Rendered = {current}
History == phase = "ready" => current = Restore
NativeStrip == phase \in {"native", "fallback"} => Rendered = slides
OneTheme == "editor" \in Rendered =>
    Eligible \cap {"day", "night"} = (IF dark THEN {"night"} ELSE {"day"})

NotFirstPaint == ~(phase = "pending" /\ first = "books")
NotOnlyCover == ~(Priority # {})
NotActiveArt == ~(phase = "ready" /\ current = "product" /\ current # first)
NotHistory == ~(phase = "ready" /\ saved = "editor" /\ first = "books")
NotNativeStrip == ~(phase = "fallback" /\ "product" \in slides)
NotOneTheme == ~(phase = "ready" /\ current = "editor" /\ dark)
=============================================================================
