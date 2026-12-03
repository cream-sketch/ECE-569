"""Independent finite-pattern audit of the archived 15-to-1 projected supports.

This is an ideal-Clifford, independent raw Z-error calculation. It neither
samples Kingston noise nor changes the historical experimental records.

Audited source commit: 302b378e6663e54a71bacdd37a74bb46e495ebee.
Usage: python scripts/verify_phase_patterns.py --source /path/to/simulation
"""
import argparse
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source', type=Path, required=True, help='Simulation repository root, or its quoted ECE-569-main directory (with trailing space).')
args = parser.parse_args()
source = args.source.expanduser().resolve()
project = source if (source / 'code/kingston_review_data.zip').is_file() else source / 'ECE-569-main '
archive_path = project / 'code/kingston_review_data.zip'
if not archive_path.is_file():
    parser.error('No code/kingston_review_data.zip found in the supplied source path.')
with ZipFile(archive_path) as archive:
    study = json.loads(archive.read('study.json'))

supports = [sum(1 << q for q in support) for support in study['projected_supports']]
assert len(supports) == 15
# A Z error on each |T> resource becomes a Z error along its rotation support.
# Four X checks diagnose the low four bits. The fifth bit changes the output
# from |T-dagger> to Z|T-dagger>, its orthogonal partner.
accepted_patterns = Counter()
for errors in range(1 << 15):
    output_z = 0
    for j, axis in enumerate(supports):
        if errors & (1 << j):
            output_z ^= axis
    if output_z & 15 == 0:
        accepted_patterns[(errors.bit_count(), bool(output_z & 16))] += 1

print('Accepted phase-error patterns by input weight and output logical error')
for (weight, is_error), count in sorted(accepted_patterns.items()):
    print(f'weight={weight:2d} logical_error={str(is_error):5s} count={count}')
assert not any(w in (1, 2) for w, logical in accepted_patterns)
assert accepted_patterns[(3, True)] == 35

# Check the ideal circuit directly: with ABCD in any computational state and
# L=l, the phase from all rotations (in T rather than Rz convention) must be
# exp(-i*pi*l/4). This also fixes the target sign, independent of noisy data.
for word in range(32):
    phase_units = sum((word & mask).bit_count() % 2 for mask in supports)
    logical = (word >> 4) & 1
    assert (phase_units + logical) % 8 == 0
print('Ideal compressed circuit phase is T-dagger on L for all 32 active input words.')

for p in (0.001, 0.01, 0.1, 1 - study['raw_logical_resource']['fidelity']):
    acceptance = sum(n * p**w * (1-p)**(15-w) for (w, err), n in accepted_patterns.items())
    logical_error = sum(n * p**w * (1-p)**(15-w) for (w, err), n in accepted_patterns.items() if err) / acceptance
    x = 1 - 2*p
    a_exact = (1 + 15*x**8)/16
    e_exact = (1 - 15*x**7 + 15*x**8 - x**15)/(2*(1 + 15*x**8))
    residual = max(abs(acceptance - a_exact), abs(logical_error - e_exact))
    assert residual < 1e-12
    print(f'p={p:.15g} acceptance={acceptance:.15g} output_error={logical_error:.15g} fidelity={1-logical_error:.15g} formula_residual={residual:.3g}')
