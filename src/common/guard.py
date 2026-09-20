# -*- coding: utf-8 -*-
"""The pre-build check: may this report be built from the evidence on hand?

Both repositories run the same guard over different property types, and the
part that is the same is the part worth sharing: which conditions stop a build
and which merely annotate it. The sentences themselves are not shared. They are
printed on the report's cover in Swedish, so every string lives in a per-repo
message table and only the severity logic lives here.

Two levels, and the line between them is the whole design:

    STOP     the report would state something the evidence does not carry.
             A coverage table that denies a document sitting in docs/, a
             coverage table that denies a document nobody has been back to the
             broker to look for, a document that arrived and has not been read
             into the fact base, a selection that has drifted from the saved
             Booli list, source pages too old to describe the market, or shared
             code in src/common that differs between the two repositories.
    WARNING  the build continues and the report prints the reason. A listing
             page that could not be read or turned out to describe someone
             else's property, pages that are getting old, an outcome that
             cannot be confirmed.

That an unreadable listing page warns rather than stops is deliberate. The
rule once bit the other way -- the brief said to abandon the work if a link
could not be read -- and a single broken page therefore locked the report for
every other property. That is the wrong trade when the build prints
"Avvikelser mot kallan" in plain text anyway: the reader learns exactly which
property rests on shaky evidence and can weigh it, instead of having no
document at all. A property with an unreadable page still carries every other
piece of evidence we hold about it.

A newly arrived document stopping the build is less obvious, because it is
good news -- the evidence got better. But it is the single largest change that
can happen to one property's evidence, and it points one way. A read survey
moves items from "inferred from build year and type" to measured, and measured
is usually dearer than the guess; a read set of accounts moves a housing
co-operative from the seller's own summary to audited figures. A report built
the day after it arrived is not merely older than the directory, it is
probably wrong in a known direction, on exactly the property where it just
stopped guessing. Letting that through with a warning would mean printing a
maximum bid we already know rests on superseded evidence.

The difference from "source changed" is that the latter is one field that may
have moved either way, often an asking price or a viewing time. A document is
a whole body of evidence changing character.

An UNCHECKED VAULT stops for the same reason one step earlier in the chain.
The rule above fires once a document has landed in docs/ -- but for the three
quarters of broker pages that build their document list in JavaScript, nothing
makes it land there, because a fetcher without a browser cannot see the vault
at all. The strict rule is then never reached: the report prints "Saknas",
the status line prints "oforandrad", and both are true of the directory while
being false about the world. So a coverage table that denies a document the
broker could publish, on an object whose listing has been re-fetched since
anyone last looked at the vault, stops too. See common/vault.py for why the
trigger is the source moving rather than a number of days.

A stop can be overridden with --forbiga-vakt. Not because the rule is
negotiable, but because a guard that can lock the build completely is a guard
people delete instead of obeying; an override that prints itself on the cover
is a deliberate decision rather than a forgotten one.
"""

# Fetch age. Deliberately not shared as a pair of numbers, because the two
# reports rest on different things moving at different speeds -- see each
# repository's own vakt.py.
DEFAULT_WARN_DAYS = 2
DEFAULT_STOP_DAYS = 14

# The keys a message table has to supply. Named here so a missing one fails
# loudly at import in the repository that forgot it, rather than silently
# printing a KeyError-shaped gap onto the cover.
REQUIRED_MESSAGES = (
    "unknown_outcome",   # (name, reason)
    "new_document",      # (name, document list)
    "vault_unchecked",   # (name, document list, when it was last looked at)
    "fetch_too_old",     # (age, date, limit)
    "fetch_aging",       # (age, date)
)


def check(messages, source_deviations, fetch_date, build_date,
          new_documents=None, document_contradictions=None,
          list_stops=None, list_warnings=None, unknown_outcome=None,
          vault_overdue=None,
          warn_days=DEFAULT_WARN_DAYS, stop_days=DEFAULT_STOP_DAYS,
          mirror_check=True):
    """Returns (stops, warnings) -- two lists of finished Swedish sentences.

    `messages` is the calling repository's table of format strings; every key
    in REQUIRED_MESSAGES must be present. Callers append their own extra rules
    to the returned lists afterwards, because the one-off rules genuinely
    differ: the house report warns about live bidding only when the fetch is
    already stale, the flat report warns about sold properties regardless.
    """
    missing = [k for k in REQUIRED_MESSAGES if k not in messages]
    if missing:
        raise KeyError("guard message table is missing: %s" % ", ".join(missing))

    stops, warnings = [], []

    # Has src/common drifted between the two repositories? Asked here rather
    # than in the build because it is the same kind of question as the saved
    # Booli list: both sources sit outside what this run can see, and both move
    # without a single file in this repository changing. A stop and not a
    # warning, because shared code that differs means one of the two reports
    # was built on something nobody reviewed on that side.
    if mirror_check:
        from common import mirror
        stops.extend(mirror.check())

    # An unreadable or mis-pointing listing page warns, it does not stop -- see
    # the module docstring. The lines still reach the report, which prints them
    # under "Avvikelser mot kallan".
    warnings.extend(source_deviations)
    stops.extend(document_contradictions or [])
    stops.extend(list_stops or [])
    warnings.extend(list_warnings or [])

    # A property that has left the list but whose page points elsewhere warns
    # like one still in the list, but the sentence is worded differently, and
    # the difference follows from what the report claims about each kind.
    #
    # For a property still in the list the page is the live source of stage and
    # price, so a page about someone else's property means its figures rest on
    # shaky evidence -- which is what "Avvikelser mot kallan" says about them.
    #
    # A departed property is printed from its preserved evidence and needs the
    # page only to answer what happened next. There it is not the figures that
    # are uncertain but the outcome, and an unanswered "what happened next" is
    # something the report can state outright instead of guessing at.
    for name in sorted(unknown_outcome or {}):
        warnings.append(messages["unknown_outcome"] % (name, unknown_outcome[name]))

    for name in sorted(new_documents or {}):
        stops.append(messages["new_document"] % (name, new_documents[name]))

    # Ordered after new_document on purpose: the two are the same rule at two
    # distances from the source, and the nearer one should be read first. An
    # object can carry both -- one document arrived and was read while another
    # is still unaccounted for -- and then the pair reads as the progress it is.
    # `vault_overdue` is {name: (documents, when it was last looked at)}, both
    # halves already worded by the calling repository.
    for name in sorted(vault_overdue or {}):
        stops.append(messages["vault_unchecked"] % ((name,) + tuple(vault_overdue[name])))

    age = (build_date - fetch_date).days
    if age >= stop_days:
        stops.append(messages["fetch_too_old"] % (age, fetch_date.isoformat(), stop_days))
    elif age >= warn_days:
        warnings.append(messages["fetch_aging"] % (age, fetch_date.isoformat()))

    return stops, warnings, age >= warn_days


def report(stops, warnings, override, messages):
    """Print the guard's verdict. Returns True when the build must stop."""
    for w in warnings:
        print("VARNING  %s" % w)
    for s in stops:
        print("STOPP    %s" % s)
    if stops and override:
        print(messages["override_used"])
        return False
    if stops:
        print(messages["build_aborted"])
        return True
    return False
