#!/usr/bin/env python3
"""Public controller. Normalize names before computing historical resume signatures."""
import sys
from mito_pipeline import main

def arguments(argv):
    names = {"its": "itsme", "mito": "mitolooper", "mitomine": "mitolooper"}
    args = list(argv)
    selected = False
    for pos, value in enumerate(args):
        if value == "--pipeline" and pos + 1 < len(args):
            args[pos+1] = names.get(args[pos+1], args[pos+1])
            selected = True
        elif value.startswith("--pipeline="):
            key = value.split("=", 1)[1]
            args[pos] = "--pipeline=" + names.get(key, key)
            selected = True
        elif value == "--branch" or value.startswith("--branch="):
            selected = True
    if not selected:
        args.extend(["--pipeline", "both"])
    return args

if __name__ == "__main__":
    try:
        sys.exit(main(arguments(sys.argv[1:])))
    except (ValueError, RuntimeError, OSError, KeyError) as error:
        sys.exit(f"ERROR: {error}")
