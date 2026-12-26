"""Finite sensitivity check on the public counts at 85349b9. No reader or manuscript input."""
import json

# A category label refers to the observed relationship, never to the truth.
CELLS = dict(transcription=178, photo_for_readers=15, garbled_source=12, equivalent=12,
             undecided=6, second_with_source=14, three_distinct=6)
TOTAL = sum(CELLS.values())


def possible(cells, counted_right, counted_wrong):
    """Enumerate possible error counts by convolving the unconstrained cells."""
    yes,no = set(counted_right),set(counted_wrong)
    if yes & no or not (yes | no) <= cells.keys() or any(type(n) is not int or n<0 for n in cells.values()):
        raise ValueError("Invalid constraints")
    totals = {sum(cells[k] for k in no)}
    for k,n in cells.items():
        if k not in (yes | no):
            totals = {old+wrong for old in totals for wrong in range(n+1)}
    return sorted(totals)


def scenarios():
    base = {"transcription","photo_for_readers","garbled_source","equivalent"}
    pairs = {"second_with_source"}
    cases = dict(
        twenty_as_errors=(base,pairs|{"three_distinct"}),
        pairs_only=(base,pairs),
        neither_assumed=(base,set()),
        garbled_unverified=(base-{"garbled_source"},pairs),
        shared_errors_possible=(base-{"transcription"},pairs))
    rows = {}
    for case,(right,wrong) in cases.items():
        counts = possible(CELLS,right,wrong)
        if counts != list(range(min(counts),max(counts)+1)):
            raise ValueError("Gap in feasible counts")
        endpoints = [min(counts),max(counts)]
        rows[case] = dict(errors=endpoints,percent=[round(100*k/TOTAL,2) for k in endpoints])
    return rows


if __name__ == "__main__":
    print(json.dumps(dict(formulas=TOTAL,cells=CELLS,ranges=scenarios()),indent=2))
