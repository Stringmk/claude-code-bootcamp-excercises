# Code Review Rubric for AI-Generated Code

One page. Read the diff once, answer each yes/no in ≤30s. Any **NO** is a blocker
until resolved. Tuned for the bugs Claude tends to miss: boundaries, error paths,
and silent assumptions about types.

## The checks

1. **Boundaries** — Are the edges handled? Empty input, a single element, the
   last index, zero/negative numbers, and an off-by-one at the loop or slice
   bound. *(If you can't point to where empty/last-element is handled: NO.)*

2. **Error paths** — Does every call that can fail (I/O, network, parse, lookup,
   conversion) have a handled failure path that doesn't swallow the error or
   leave state half-written? *(Bare `except`, ignored return codes, no rollback: NO.)*

3. **Null / missing** — Is every value that could be `None`, missing key, or
   absent field checked before it's used or dereferenced? *(`.get()` without a
   default, `dict[key]` on optional data, chained attribute access: NO.)*

4. **Type assumptions** — Does the code assume a type/shape it never verifies?
   String-vs-number coercion, list-vs-scalar, truthiness of `0`/`""`/`[]`,
   timezone-naive vs aware datetimes. *(Implicit `int(x)` on user input,
   `if value:` meant as `if value is not None:`: NO.)*

5. **Hidden assumptions** — Are the function's preconditions either enforced or
   documented? Sorted input, non-empty collection, file already exists, caller
   already validated. *(Assumption stated nowhere and unchecked: NO.)*

6. **Resource & state** — Are files/handles/locks/connections closed on every
   path including errors, and is no shared/global state mutated unsafely?
   *(Open without `with`, missing `finally`, concurrent write to shared data: NO.)*

7. **Contract match** — Does the change actually do what the description/issue
   asked, with return values, exit codes, and side effects matching the stated
   contract? *(Returns `None` where a value is documented, wrong exit code: NO.)*

8. **Tests for the gaps** — Is there at least one test covering an edge case or
   error path above — not just the happy path? *(Only the obvious success case
   is tested: NO.)*

---
**Verdict:** Ship only if all applicable checks are YES. Each NO needs a fix or an
explicit, written justification before merge.
