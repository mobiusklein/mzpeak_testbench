from pathlib import Path

from pyteomics import mzml
from mzpeak import MzPeakFile

import click


@click.command()
@click.argument("mzml_path", type=click.Path(readable=True, exists=True, path_type=Path))
def main(mzml_path: Path):
    mzpeak_path = mzml_path.with_suffix(".mzpeak")
    mzml_reader = mzml.MzML(str(mzml_path), use_index=True)
    mzpeak_reader = MzPeakFile(mzpeak_path)
    print(f"{len(mzml_reader)} entries in mzML reader")
    print(f"{len(mzpeak_reader)} MS spectra in mzPeak reader")
    n = len(mzpeak_reader)
    if mzpeak_reader.wavelength_data:
        n += len(mzpeak_reader.wavelength_data)
        print(f"{len(mzpeak_reader.wavelength_data)} UV spectra in mzPeak reader")
    assert len(mzml_reader) == n

    print("Comparing MS spectra")
    for spec in mzpeak_reader:
        ref_spec = mzml_reader.get_by_id(spec['id'])
        assert spec['id'] == ref_spec['id']
        # Wavelength spectra are stored in the same collection in mzML but a
        # separate collection in mzPeak so indices would no longer be in sync
        if not mzpeak_reader.wavelength_data:
            assert spec['index'] == ref_spec['index']
        assert spec['ms level'] == ref_spec['ms level']

        arrays = {k for k in spec.keys() if k.startswith(" array")} | {k for k in ref_spec.keys() if k.startswith(" array")}
        for key in arrays:
            arr = spec.get(key)
            ref_arr = ref_spec.get(key)
            diff = 0
            for i, (a, b) in enumerate(zip(arr, ref_arr)):
                if abs(a - b) > 1e-5:
                    print(f'spectrum {key} {spec["index"]} [{i}] {a} - {b} = {abs(a - b)} > 1e-5')
                    diff += 1
            assert diff == 0, f"{key} had {diff} points that were too different"



if __name__ == '__main__':
    main.main()