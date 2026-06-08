
stage:
    bash sparse_checkout_mzml.sh

convert:
    #!/usr/bin/env bash

    export LANG=C.UTF-8
    export RUST_LOG=debug

    python -u run_on_mzml.py -t convert_trace.json "mzpeak_prototyping convert -d {}" pwiz_mzml 2>&1 | tee convert_log.txt

clean:
    python remove_mzpeak.py pwiz_mzml

compare:
    #!/usr/bin/env bash

    export LANG=C.UTF-8

    python -u run_on_mzml.py -t compare_trace.json "python compare_mzml_mzpeak.py {}" pwiz_mzml 2>&1 | tee compare_log.txt
