"""Verify that the certificate names exactly the archived directions."""
import argparse
import ast
from hashlib import sha256
from itertools import product
import json
from math import isqrt
from pathlib import Path
import re

ARCHIVE_SHA = {
    96: 'a781dbc59ca39c4169c5cd2d40304c2f1479e8e343955aafed19e1f9874b84c3',
    128: '37ca36b5beba81dc52f01c25e27275d5ab15a3013f598f4d047687898bc6d4b8',
}
RADII = {'lowModes': 10, 'highModes': 214}


def archive_modes(path, mesh):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == ARCHIVE_SHA[mesh]
    record = json.loads(data)
    assert record['mesh'] == mesh
    return {shell['radius_squared']: [tuple(mode) for mode in shell['directions']]
            for shell in record['shells']}


def finite_modes(radius):
    bound = isqrt(radius)
    return [vector for vector in product(range(-bound, bound + 1), repeat=3)
            if sum(axis**2 for axis in vector) == radius
            and vector > tuple(-axis for axis in vector)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mesh96', type=Path)
    parser.add_argument('mesh128', type=Path)
    args = parser.parse_args()
    first = archive_modes(args.mesh96, 96)
    assert first == archive_modes(args.mesh128, 128)
    here = Path(__file__).resolve().parent
    for name in ('Challenge.lean','Solution.lean'):
        source = (here/name).read_text()
        for definition, radius in RADII.items():
            match = re.search(rf'^def {definition} : List Mode := (\[.*\])$', source, re.MULTILINE)
            assert match and ast.literal_eval(match[1]) == first[radius] == finite_modes(radius)
    print(json.dumps({'scope':'certificate-source binding to both DESI mesh archives',
                      'antipodal_pairs': {radius:len(rows) for radius,rows in first.items()},
                      'mesh_archive_sha256':ARCHIVE_SHA}, indent=2))


if __name__ == '__main__':
    main()
