--------------------- MODULE JournalPublication ---------------------
EXTENDS FiniteSets, Naturals
\* @spec JRN-004 JRN-005 JRN-007 JRN-008 WRITING-003
\* Independent draft flags in one static build. SpecPasa is a curated
\* page, Crafty Hands is an external action. Neither has a feed entry.
\* Two articles and two projects give 16 possible snapshots. Both spellings
\* of Work use a host redirect and Career is a static page.
CONSTANT Fault
Articles == {"birthday", "origin"}
Projects == {"parents", "llmusage"}
Entries == Articles \cup Projects
Work == {"/work", "/work/"}
Career == "/career/"
Paths == [birthday |-> "/blog/birthday/", origin |-> "/blog/origin/",
          parents |-> "/projects/parents/", llmusage |-> "/projects/llmusage/",
          spec |-> "/projects/specpasa/"]

VARIABLES stage, drafts, posts, catalogue, pages, directory, bodies, feed,
          sitemap, related, canonical, legacy, route, seen
vars == <<stage, drafts, posts, catalogue, pages, directory, bodies, feed,
          sitemap, related, canonical, legacy, route, seen>>

Init ==
    /\ drafts \in SUBSET Entries /\ legacy \in Work /\ stage = "content"
    /\ posts = {} /\ catalogue = {} /\ pages = {} /\ directory = {}
    /\ bodies = {} /\ feed = {} /\ sitemap = {} /\ related = {}
    /\ canonical = [id \in {} |-> ""] /\ route = legacy /\ seen = {}

SelectPublic ==
    /\ stage = "content" /\ stage' = "selected"
    /\ posts' = Articles \ drafts
    /\ catalogue' = (Projects \ drafts) \cup {"spec", "crafty"}
    /\ UNCHANGED <<drafts, pages, directory, bodies, feed, sitemap, related,
                   canonical, legacy, route, seen>>

Details == posts \cup (catalogue \ {"crafty"})
RelatedTargets == {"origin", "parents"}
Leak(rule) == IF Fault = rule THEN drafts ELSE {}
Generate ==
    /\ stage = "selected" /\ stage' = "built"
    /\ pages' = Details \cup Leak("PublicPages")
    /\ directory' = posts \cup catalogue \cup Leak("SearchDirectory")
    /\ bodies' = posts \cup (Articles \cap Leak("ArticleBodies"))
    /\ feed' = IF Fault = "PublishedFeed" THEN Entries ELSE Entries \ drafts
    /\ sitemap' = Details \cup Leak("SiteMap")
    /\ related' = RelatedTargets \cap (Details \cup Leak("RelatedLinks"))
    /\ canonical' = [id \in pages' |->
         IF Fault = "UniqueCanonicals" /\ id = "parents" THEN Paths.spec ELSE Paths[id]]
    /\ UNCHANGED <<drafts, posts, catalogue, legacy, route, seen>>

\* A host rule for each spelling, then the static Career destination.
Redirects == IF Fault = "WorkToCareer" THEN Work \cup {Career} ELSE Work
Follow ==
    /\ stage = "built" /\ route \in Redirects /\ route \notin seen
    /\ seen' = seen \cup {route}
    /\ route' = IF route \in Work THEN Career ELSE legacy
    /\ stage' = IF route' \in Redirects /\ route' \notin seen' THEN "built" ELSE "resolved"
    /\ UNCHANGED <<drafts, posts, catalogue, pages, directory, bodies, feed,
                   sitemap, related, canonical, legacy>>
Done == stage = "resolved" /\ UNCHANGED vars
Next == SelectPublic \/ Generate \/ Follow \/ Done

Built == stage \in {"built", "resolved"}
Public == Entries \ drafts
ExpectedPages == Public \cup {"spec"}
PublicPages == Built => pages = ExpectedPages
SearchDirectory == Built => directory = ExpectedPages \cup {"crafty"}
ArticleBodies == Built => bodies = (Public \cap Articles)
PublishedFeed == Built => feed = Public
SiteMap == Built => sitemap = ExpectedPages
RelatedLinks == Built => related = (Public \cap RelatedTargets)
UniqueCanonicals == Built =>
    /\ DOMAIN canonical = pages
    /\ Cardinality({canonical[id] : id \in pages}) = Cardinality(pages)
    /\ \A id \in pages : canonical[id] = Paths[id]
WorkToCareer == stage = "resolved" => route = Career /\ route \notin seen /\ seen = {legacy}

Mixed == stage = "built" /\ drafts = {"origin", "llmusage"}
NotPublicPages == ~Mixed
NotSearchDirectory == ~Mixed
NotArticleBodies == ~Mixed
NotPublishedFeed == ~Mixed
NotSiteMap == ~Mixed
NotRelatedLinks == ~Mixed
NotUniqueCanonicals == ~(Mixed /\ Cardinality(pages) > 1)
NotWorkToCareer == ~(stage = "resolved" /\ legacy = "/work")
NotWorkSlash == ~(stage = "resolved" /\ legacy = "/work/")
======================================================================
