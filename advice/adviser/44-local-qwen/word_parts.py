"""Factor ordered rows into reusable word choices, without scores or references."""

def parts(lines):
    """Split at exact, unique and identically ordered words. Earlier choices come first."""
    if not lines:
        raise ValueError("No baseline")
    first = lines[0]
    candidates = [s for s in first if len(s) >= 2 and s.isalpha() and all(row.count(s) == 1 for row in lines)]
    positions = [{s: row.index(s) for s in candidates} for row in lines]
    dividers = [s for s in candidates if all((p[t] < p[s]) == (positions[0][t] < positions[0][s])
                                            for t in candidates for p in positions)]
    blocks = [[] for _ in range(len(dividers)+1)]
    for row, pos in zip(lines, positions):
        cuts = [-1] + [pos[s] for s in dividers] + [len(row)]
        for block, a, b in zip(blocks, cuts[:-1], cuts[1:], strict=True):
            stretch = tuple(row[a+1:b])
            if stretch not in block:
                block.append(stretch)
    return blocks, dividers


def branches(lines, protected=False):
    blocks, dividers = parts(lines)
    def marks(span):
        return sum(t.count("¤") for t in span)
    result = []
    for i, block in enumerate(blocks):
        if protected:
            block = [s for s in block if marks(s) == marks(block[0])]
        result.append(block)
        if i < len(dividers):
            result.append([(dividers[i],)])
    return result
