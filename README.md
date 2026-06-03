# AWS

Sage code for the 2020 Arizona Winter School course
"Computational tools for quadratic Chabauty": 3-adic heights on elliptic curves,
and double Coleman integrals and local p-adic heights on hyperelliptic curves.

## Use it without rebuilding Sage

`aws_patch.py` rebinds the methods onto the live Sage classes at load time, so no
library files are replaced and no rebuild is needed. Keep it next to the three
`.py` files, and in a Sage session:

```python
sage: import sys; sys.path.insert(0, "/path/to/AWS")
sage: from aws_patch import apply_aws_patches
sage: apply_aws_patches()
sage: EllipticCurve('389a1').padic_regulator(3)
```

Add those lines to `~/.sage/init.sage` to apply it automatically.

## Or replace the library files and rebuild

Replace these with the versions here, then rebuild Sage:

* src/sage/schemes/elliptic_curves/padics.py
* src/sage/schemes/hyperelliptic_curves/hyperelliptic_generic.py
* src/sage/schemes/hyperelliptic_curves/hyperelliptic_padic_field.py

## Sage versions

Written for Sage 9.8. On a newer Sage the elliptic 3-adic heights work as
expected, but some genus-2 Coleman integrals can differ, because Sage's
Frobenius/Monsky-Washnitzer code changed since 9.8 (both options the same way).

Last updated June 7, 2023. Built on Sage 9.8.
