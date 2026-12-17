------------------------ MODULE JournalSearch ------------------------
\* @spec JRN-004 WRITING-003
\* One document and shared index. A and B stand for different trimmed
\* inputs. shown identifies the query used to filter the visible rows.
\* At most one request is pending. A failure includes an incomplete
\* response. Edits and retries may repeat until the document closes.
CONSTANT Fault
VARIABLES query, phase, started, shown, retryVisible, retried, last
vars == <<query, phase, started, shown, retryVisible, retried, last>>

Init == /\ query = "" /\ phase = "idle" /\ started = "" /\ shown = ""
        /\ retryVisible = FALSE /\ retried = FALSE /\ last = "open"

TypeQuery ==
    /\ phase # "closed"
    /\ query' \in {"A", "B"} /\ query' # query
    /\ phase' = IF phase = "idle" THEN "pending" ELSE phase
    /\ started' = IF phase = "idle" THEN query' ELSE started
    /\ shown' = query' /\ retryVisible' = (phase = "failed")
    /\ last' = "type" /\ UNCHANGED retried

Clear ==
    /\ phase # "closed" /\ query # ""
    /\ query' = "" /\ shown' = "" /\ retryVisible' = FALSE /\ last' = "clear"
    /\ UNCHANGED <<phase, started, retried>>

Receive ==
    /\ phase = "pending" /\ phase' = "ready" /\ last' = "success"
    /\ shown' = IF (Fault = "CurrentQuery" /\ query # "") \/
                   (Fault = "Cleared" /\ query = "") \/
                   (Fault = "RetryResult" /\ retried /\ query # "")
                THEN started ELSE query
    /\ retryVisible' = FALSE /\ UNCHANGED <<query, started, retried>>

Fail ==
    /\ phase = "pending" /\ phase' = "failed" /\ last' = "failure"
    /\ shown' = IF Fault = "MetadataFallback" /\ query # "" THEN started ELSE query
    /\ retryVisible' = (query # "")
    /\ UNCHANGED <<query, started, retried>>

Retry ==
    /\ phase = "failed" /\ retryVisible
    /\ phase' = "pending" /\ started' = query /\ retried' = TRUE
    /\ retryVisible' = FALSE /\ last' = "retry" /\ UNCHANGED <<query, shown>>

Close == /\ phase # "closed" /\ phase' = "closed"
         /\ UNCHANGED <<query, started, shown, retryVisible, retried, last>>
Done == phase = "closed" /\ UNCHANGED vars
Next == TypeQuery \/ Clear \/ Receive \/ Fail \/ Retry \/ Close \/ Done

CurrentQuery == shown = query
Cleared == query = "" => shown = "" /\ ~retryVisible
MetadataFallback == phase = "failed" => shown = query /\ retryVisible = (query # "")
RetryResult == retried /\ last = "success" => shown = query /\ ~retryVisible

Late == query # "" /\ query # started
NotCurrentQuery == ~(last = "success" /\ Late /\ ~retried)
NotCleared == ~(last = "success" /\ query = "")
NotMetadataFallback == ~(phase = "failed" /\ last = "failure" /\ Late)
NotRetryResult == ~(retried /\ last = "success" /\ Late)
NotTerminal == ~(phase = "closed" /\ last = "success")
=======================================================================
