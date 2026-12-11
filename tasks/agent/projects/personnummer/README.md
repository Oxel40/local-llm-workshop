# pnr

Validation and parsing of Swedish personal identity numbers (personnummer and
samordningsnummer). See the docstring in `pnr/personnummer.py` for the rules.

```sh
python3 -c "import pnr; print(pnr.parse('811218-9876'))"
python3 -m unittest
```

There are no tests yet.
