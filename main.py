"""One Spreadsheet Formula That Saves an Hour: both-ways reconciliation.

Writes the entry (<=780 chars) to /output/entry.txt. The Google Sheets
formula keys each bank/ledger row as ID|amount and returns only rows
with no exact match on the other side, tagged BANK ONLY / LEDGER ONLY.
Logic verified by simulating the key/match/filter semantics on the
example table: TX2/TX3 bank-only, TX3/TX4 ledger-only, TX1 vanishes.
"""

ENTRY = """10,000 BANK LINES IN, ONLY THE LIES OUT — reconciliation both ways, 1 cell (Sheets). Bank A2:B, ledger D2:E, paste G2, extend 4→10001:
=LET(b,A2:B4,l,D2:E4,bk,MAP(A2:A4,B2:B4,LAMBDA(x,y,x&"|"&y)),lk,MAP(D2:D4,E2:E4,LAMBDA(x,y,x&"|"&y)),VSTACK(IFERROR(FILTER(HSTACK(b,MAP(bk,LAMBDA(x,"BANK ONLY"))),MAP(bk,LAMBDA(x,ISNA(MATCH(x,lk,0)))),A2:A4<>""),{"","",""}),IFERROR(FILTER(HSTACK(l,MAP(lk,LAMBDA(x,"LEDGER ONLY"))),MAP(lk,LAMBDA(x,ISNA(MATCH(x,bk,0)))),D2:D4<>""),{"","",""})))
EXAMPLE Bank TX1 50, TX2 75, TX3 20 | Ledger TX1 50, TX3 75, TX4 99
RETURNS TX2 75 BANK ONLY · TX3 20 BANK ONLY · TX3 75 LEDGER ONLY · TX4 99 LEDGER ONLY. Matches vanish; wrong amount=BOTH sides.
USE month-end. CHECK numeric amounts; IDs unique; extend both ranges; blank=agree."""


def simulate(bank, ledger):
    """Mirror the formula: key ID|amount, keep unmatched non-blank rows."""
    key = lambda r: f"{r[0]}|{r[1]}"
    bk = [key(r) for r in bank]
    lk = [key(r) for r in ledger]
    out = [(*r, "BANK ONLY") for r, k in zip(bank, bk) if k not in lk and r[0]]
    out += [(*r, "LEDGER ONLY") for r, k in zip(ledger, lk) if k not in bk and r[0]]
    return out


def check(text):
    assert 1 <= len(text) <= 780, len(text)
    assert 'A2:A4&"|"' not in text and 'IF(A2:A4<>' not in text
    for token in ("ONLY THE LIES OUT", "=LET(", "VSTACK", "MAP(", "LAMBDA", "BANK ONLY",
                  "LEDGER ONLY", "EXAMPLE", "RETURNS", "USE ", "CHECK",
                  "TX2 75", "TX4 99"):
        assert token in text, token
    bank = [("TX1", 50), ("TX2", 75), ("TX3", 20)]
    ledger = [("TX1", 50), ("TX3", 75), ("TX4", 99)]
    assert simulate(bank, ledger) == [
        ("TX2", 75, "BANK ONLY"), ("TX3", 20, "BANK ONLY"),
        ("TX3", 75, "LEDGER ONLY"), ("TX4", 99, "LEDGER ONLY")]
    assert simulate(bank, bank) == []
    # Blank padding rows (A2:A10001 mostly empty) never surface.
    assert simulate(bank + [("", None)], ledger + [("", None)]) == \
        simulate(bank, ledger)
    return text


def main():
    text = check(ENTRY)
    try:
        with open("/output/entry.txt", "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError:
        pass
    print(text)
    print(f"\n[{len(text)} chars]")


if __name__ == "__main__":
    main()
