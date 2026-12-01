# 0003 · Verified data only

**Status:** accepted

## Decision

Every university and program page was checked against its official site on 2026-12-01 and written in our own words, with its link (see `SOURCES.md`). Where the official page does not state something (for example fees for KAUST Academy or PMU), the catalog says `varies` instead of guessing. An unverified diploma advert that circulates in group chats is kept out of the index on purpose (`X01`), and the golden dataset checks that the assistant abstains on it.

## Consequences

- The catalog is small (24 items, 11 universities) but every item can be defended.
- Answers that the sources cannot support become "I could not find this in my verified sources", never a guess.
