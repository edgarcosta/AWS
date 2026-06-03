r"""
Load the AWS modifications (https://github.com/jbalakrishnan/AWS) at runtime, with
no Sage rebuild: rebind the added/modified methods onto the live Sage classes
instead of replacing library files.

Usage (keep this file next to the three AWS .py files)::

    sage: import sys; sys.path.insert(0, "/path/to/AWS")
    sage: from aws_patch import apply_aws_patches
    sage: apply_aws_patches()
    sage: EllipticCurve('389a1').padic_regulator(3)

Written for Sage 9.8. On a newer Sage the elliptic 3-adic heights behave as
expected, but some genus-2 Coleman integrals can differ, because Sage's
Frobenius/Monsky-Washnitzer code changed since 9.8 (file replacement shows the
same difference).
"""

import os
import traceback
import warnings

try:
    _THIS_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:                       # __file__ may be unset under load()
    _THIS_DIR = os.getcwd()

# Methods the AWS files add or change relative to their Sage 9.8 base.
PADICS_METHODS = [
    "_normalize_padic_lseries", "padic_lseries", "padic_height_pairing_matrix",
    "padic_height", "padic_height_via_multiply", "padic_sigma",
    "padic_sigma_truncated", "padic_E2", "matrix_of_frobenius",
]
HG_METHODS = ["cup_product_matrix", "finite_weierstrass_points",
              "local_coord", "local_coordinates_at_infinity"]
HPF_METHODS = [
    "Bm", "Bp", "alpha", "coleman_integrals_on_basis", "coleman_integrals_on_basis_to_z",
    "cup", "diff", "differential_log", "double_integrals_on_basis",
    "double_integrals_on_basis_via_teich", "eta_integral", "find_pth_root_point",
    "frob_diff_nw", "frob_diff_wstrass", "frob_psi_diff", "froby", "height",
    "init_height", "is_good", "is_neg_disc", "is_ordinary",
    "local_analytic_interpolation", "local_analytic_interpolation_cyclotomic",
    "local_coord_with_z", "neg_point", "omega_integral", "psiA_cup_psiB",
    "psi_alpha", "recip_froby", "res", "res_alpha_int_beta", "square_root_extension",
    "sum_of_local_symbols", "sum_of_local_symbols_extension",
    "tiny_double_integral_in_infinite_disc", "tiny_double_integrals_on_basis",
    "tiny_double_integrals_on_basis_to_z", "tiny_integrals_on_basis",
    "tiny_integrals_on_basis_to_z",
]

# basename, module name, package (the package lets "from . import ..." resolve).
_FILES = [
    ("padics.py", "sage.schemes.elliptic_curves.padics",
     "sage.schemes.elliptic_curves"),
    ("hyperelliptic_generic.py",
     "sage.schemes.hyperelliptic_curves.hyperelliptic_generic",
     "sage.schemes.hyperelliptic_curves"),
    ("hyperelliptic_padic_field.py",
     "sage.schemes.hyperelliptic_curves.hyperelliptic_padic_field",
     "sage.schemes.hyperelliptic_curves"),
]


def _exec_aws_file(path, fullname, package):
    """Exec one AWS file as a module namespace, with __package__ set so its
    relative imports resolve against the running Sage."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        with open(path) as fh:
            code = compile(fh.read(), path, "exec")
        ns = {"__name__": fullname, "__file__": path,
              "__package__": package, "__builtins__": __builtins__}
        exec(code, ns)
    return ns


def apply_aws_patches(aws_dir=None, verbose=True):
    r"""
    Rebind the AWS added/modified methods onto the live Sage classes.

    INPUT:

    - ``aws_dir`` -- directory holding the three AWS files (default: this script's)
    - ``verbose`` -- bool (default: ``True``); print a per-file summary

    OUTPUT: a dict mapping each patched class to the method names rebound.
    """
    from sage.schemes.elliptic_curves.ell_rational_field import EllipticCurve_rational_field
    from sage.schemes.hyperelliptic_curves.hyperelliptic_generic import HyperellipticCurve_generic
    from sage.schemes.hyperelliptic_curves.hyperelliptic_padic_field import HyperellipticCurve_padic_field

    if aws_dir is None:
        aws_dir = _THIS_DIR
    missing = [b for (b, _, _) in _FILES if not os.path.exists(os.path.join(aws_dir, b))]
    if missing:
        raise FileNotFoundError(
            "aws_patch: %s not found in %r; pass apply_aws_patches('/path/to/AWS')."
            % (missing, aws_dir))

    # target class, method names, how to fetch a method object from the file's namespace
    jobs = [
        (EllipticCurve_rational_field, PADICS_METHODS,
         lambda ns, n: ns.get(n)),
        (HyperellipticCurve_generic, HG_METHODS,
         lambda ns, n: ns["HyperellipticCurve_generic"].__dict__.get(n)),
        (HyperellipticCurve_padic_field, HPF_METHODS,
         lambda ns, n: ns["HyperellipticCurve_padic_field"].__dict__.get(n)),
    ]

    applied, errors = {}, {}
    for (target, names, fetch), (base, full, pkg) in zip(jobs, _FILES):
        try:
            ns = _exec_aws_file(os.path.join(aws_dir, base), full, pkg)
            got = [n for n in names if fetch(ns, n) is not None]
            for n in got:
                setattr(target, n, fetch(ns, n))
            applied[target.__name__] = got
            if verbose:
                print("[%-30s] rebound %2d methods onto %s" % (base, len(got), target.__name__))
        except Exception as exc:                # report, do not hide
            errors[base] = "".join(traceback.format_exception_only(type(exc), exc)).strip()
            if verbose:
                print("[%-30s] ERROR: %s" % (base, errors[base]))

    if errors:
        raise RuntimeError("aws_patch: %d file(s) failed to load: %s"
                           % (len(errors), ", ".join(errors)))
    return applied
