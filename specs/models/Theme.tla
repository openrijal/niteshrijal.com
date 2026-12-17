----------------------------- MODULE Theme -----------------------------
\* @spec JRN-002
\* A parser-blocking script runs before paint. DOM ready exposes the button.
\* Handlers run to completion. Missing/invalid values mean system preference.
\* A restore samples storage afresh, including after a failed write or Back.
VARIABLES phase, system, choice, dark, pressed, sample, prior

Values == {"light", "dark", "system", "denied"}
Init ==
    /\ phase \in {"head", "scriptless"}
    /\ system \in BOOLEAN
    /\ choice = "system"
    /\ dark = FALSE
    /\ pressed = "hidden"
    /\ sample = "none"
    /\ prior = "system"

Apply(pref, os, stage) ==
    /\ phase' = stage
    /\ system' = os
    /\ choice' = pref
    /\ dark' = IF pref = "system" THEN os ELSE pref = "dark"
    /\ pressed' = IF stage = "ready" THEN dark' ELSE "hidden"

Read(value) == IF value = "denied" THEN choice ELSE value
Restore ==
    /\ phase \in {"head", "paint", "ready"}
    /\ sample' \in Values
    /\ prior' = choice
    /\ Apply(Read(sample'), system, IF phase = "head" THEN "paint" ELSE phase)
DomReady ==
    /\ phase = "paint"
    /\ Apply(choice, system, "ready")
    /\ UNCHANGED <<sample, prior>>
SystemChange ==
    /\ phase \in {"paint", "ready"}
    /\ Apply(choice, ~system, phase)
    /\ UNCHANGED <<sample, prior>>
Toggle ==
    /\ phase = "ready"
    /\ Apply(IF dark THEN "light" ELSE "dark", system, "ready")
    /\ sample' = "local"
    /\ prior' = IF dark THEN "light" ELSE "dark"
NoScript == phase = "scriptless" /\ UNCHANGED <<phase, system, choice, dark, pressed, sample, prior>>
Next == Restore \/ DomReady \/ SystemChange \/ Toggle \/ NoScript

Saved == phase \in {"paint", "ready"} /\ sample \in {"light", "dark"}
SavedWins == Saved => dark = (sample = "dark")
NotSavedWins == ~(Saved /\ phase = "paint" /\ ~system /\ sample = "dark")

Automatic == phase \in {"paint", "ready"} /\ choice = "system"
FollowsSystem == Automatic => dark = system
NotFollowsSystem == ~(Automatic /\ system /\ sample = "denied")

Manual == sample \in {"local", "denied"} /\ prior # "system"
KeepsChoice == Manual => choice = prior /\ dark = (prior = "dark")
NotKeepsChoice == ~(Manual /\ sample = "denied" /\ dark # system)

SwitchMatches == phase = "ready" => pressed = dark
NotSwitchMatches == ~(phase = "ready" /\ sample = "local" /\ dark)

HiddenUntilReady == phase # "ready" => pressed = "hidden"
NotHiddenUntilReady == ~(phase = "scriptless")
========================================================================
