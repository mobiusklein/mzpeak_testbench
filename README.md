A test suite for evaluating mzPeak conversion against the ProteoWizard test dataset.


## Prerequisites

- `mzpeak_prototyping` Rust CLI installed from <https://github.com/HUPO-PSI/mzPeak>, which requires a working Rust and `cargo` install.
- Python 3.12+ installed
- `pyteomics`, `click` Python packages from PyPI
- `mzpeak` Python library installed from <https://github.com/HUPO-PSI/mzPeak/tree/main/python>
- `just` or GNU `make`


## Running the commands

```bash
just stage clean convert compare
```

### stage

This will perform a sparse checkout of <https://github.com/ProteoWizard/pwiz>, pulling down *only* the test mzML files from `pwiz/data/vendor_reader/` into `pwiz_mzml/`. Hopefully in the future we can run this on all the vendor formats. For now we rely on the semantic compatibility of mzML to the vendor raw data for transitive equivalence.

See `sparse_checkout_mzml.sh`

### clean

This removes any lingering `.mzpeak` files left on the file system under `pwiz_mzml/`.

See `remove_mzpeak.py`

### convert

Runs `mzpeak_prototyping convert` on all mzML files in `pwiz_mzml/`. **TODO**: `convert` doesn't exit with an error if a file conversion fails. This needs to be fixed.

### compare

Runs `compare_mzml_mzpeak.py` on all `.mzML` and paired `.mzpeak` files. **TODO**: cover more metadata, currently just tests identifiers and signal arrays for spectra.