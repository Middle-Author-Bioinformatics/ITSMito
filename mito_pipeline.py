#!/usr/bin/env python3
"""Legacy import surface and MITSscan branch orchestration."""
import os
import sys
from pathlib import Path

ENGINE = Path(os.environ.get("MITOMINE_DIR", Path(__file__).resolve().parent.parent / "MitoMine")).expanduser().resolve()
if not (ENGINE / "mitomine_engine.py").is_file():
    sys.exit(f"MitoMine missing at {ENGINE}. Run bash install.sh or set MITOMINE_DIR.")
sys.path.append(str(ENGINE))
import mitomine_engine as engine
from mitomine_engine import *  # retain legacy imports used by reporting and tools

def parser(require_pipeline=False):
    return engine.parser(require_pipeline=require_pipeline, combined=True)


def run_nuclear(root, runner, sample, args):
    """Run after read-based recovery and before any WGS fallback."""
    idir = attempt_dir(root, runner, "itsme", root/"02_itsme")
    return runner.run("itsme", "itsme", ["-1", sample.r1, "-2", sample.r2,
                          "--db-dir", args.itsme_db, "-o", idir/"output",
                          "-t", args.threads, "-m", args.memory, "--sensitivity", args.itsme_sensitivity],
                          idir, args.itsme_timeout*60,
                          [idir/"output"/"run_summary.txt"])


def run_itsme_only(args,pairs):
    """Standalone rDNA batches need no mitochondrial metadata or databases."""
    if not args.itsme_db or not args.itsme_db.expanduser().is_dir():
        raise ValueError("ITSME requires --itsme-db pointing to the existing rRNA database root")
    if args.threads<1 or args.memory<1 or args.itsme_timeout<=0:
        raise ValueError("Threads, memory and ITSME timeout must be positive")
    args.itsme_db=args.itsme_db.expanduser().resolve()
    selected=dict(pairs)
    if args.samples:
        sheet=args.samples.expanduser().resolve()
        with sheet.open(newline="") as f:
            reader=csv.DictReader(f,delimiter="\t")
            if "sample" not in (reader.fieldnames or []):
                raise ValueError("Optional ITSME sample sheet needs a sample column")
            names=[row["sample"].strip() for row in reader]
        if len(names)!=len(set(names)) or any(name not in pairs for name in names):
            raise ValueError("Duplicate sample name or missing read pair in sample sheet")
        selected={name:pairs[name] for name in names}
    if args.only_sample:
        if args.only_sample not in selected:
            raise ValueError(f"Sample not found: {args.only_sample}")
        selected={args.only_sample:selected[args.only_sample]}
    if not selected:
        raise ValueError("No samples selected")
    if any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*",name) for name in selected):
        raise ValueError("Sample names must begin with a letter/digit and contain only letters, digits, _, . or -")
    commands,environment_rows=resolve_commands(args,["itsme"])
    import fcntl
    args.outdir.mkdir(parents=True,exist_ok=True)
    with (args.outdir/".pipeline.lock").open("w") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another pipeline is writing this output directory")
        if environment_rows:
            atomic_json(args.outdir/"environment_selection.json",environment_rows)
            write_table(args.outdir/"environment_selection.tsv",environment_rows,
                        ["tool","status","environment","entrypoint","alternatives","note"])
        results=[]
        for name,(r1,r2) in selected.items():
            print(f"\n=== {name}: ITSME ===",flush=True)
            root=args.outdir/name
            root.mkdir(parents=True,exist_ok=True)
            try:
                payload={"version":VERSION,"pipeline":"itsme","sample":name,
                         "reads":[stamp(r1),stamp(r2)],"itsme_db":str(args.itsme_db),
                         "commands":commands,"threads":args.threads,"memory":args.memory,
                         "timeout":args.itsme_timeout,"sensitivity":args.itsme_sensitivity}
                checkpoint=root/"run_config.json"
                if checkpoint.exists():
                    if not args.resume:
                        raise ValueError(f"{root} already has a run; use --resume or a new output directory")
                    if json.loads(checkpoint.read_text())!=payload:
                        raise ValueError("Inputs/settings/pipeline changed; use a new output directory")
                    compacted=root/"cleanup.json"
                    if compacted.exists() and json.loads(compacted.read_text()).get("compacted"):
                        from compact_outputs import validate_retained
                        validate_retained(root)
                        results.append(json.loads((root/"final/summary.json").read_text()))
                        print("  outputs: CACHED finalized compact results",flush=True)
                        continue
                elif any(root.iterdir()):
                    raise ValueError(f"{root} is nonempty without a matching checkpoint")
                atomic_json(checkpoint,payload)
                (root/"ITSME").mkdir(exist_ok=True)
                (root/"MitoLooper").mkdir(exist_ok=True)
                runner=Runner(root,commands,args.resume,args.dry_run)
                work=attempt_dir(root,runner,"itsme",root/"itsme")
                output=work/"output"
                ok=runner.run("itsme","itsme",
                              ["-1",r1,"-2",r2,"--db-dir",args.itsme_db,"-o",output,
                               "-t",args.threads,"-m",args.memory,"--sensitivity",args.itsme_sensitivity],
                              work,args.itsme_timeout*60,[output/"run_summary.txt"])
                result={"sample":name,"pipeline":"itsme","status":"planned" if args.dry_run else "completed" if ok else "failed",
                        "itsme_ok":ok,"itsme_output":str(output),"failed_stages":[] if ok else ["itsme"]}
                atomic_json(root/"stages.json",runner.events)
                write_table(root/"stages.tsv",runner.events,["stage","status","reason","returncode","elapsed_seconds","log","command"])
                atomic_json(root/"final/summary.json",result)
                result=finalize_outputs(root,args,result)
            except (ValueError,RuntimeError,OSError) as error:
                print(f"ERROR [{name}]: {error}",file=sys.stderr)
                result={"sample":name,"pipeline":"itsme","status":"failed","error":str(error)}
            results.append(result)
        from itsme_reporting import ITS_FIELDS, refresh_itsme_reports
        previous={p.parent.parent.name:json.loads(p.read_text()) for p in args.outdir.glob("*/final/summary.json")}
        previous.update({r["sample"]:r for r in results})
        write_table(args.outdir/"cohort_summary.csv",list(previous.values()),
                    ["sample","pipeline","status","itsme_ok","itsme_output","final_directory","failed_stages","error","cleanup_error",*ITS_FIELDS],",")
        atomic_json(args.outdir/"last_invocation.json",{"version":VERSION,"pipeline":"itsme","results":results})
        if not args.dry_run:
            refresh_itsme_reports(args.outdir)
        return 1 if any(r["status"]=="failed" or r.get("cleanup_error") for r in results) else 0


def main(argv=None,require_pipeline=False):
    cli=parser(require_pipeline=require_pipeline)
    args = cli.parse_args(argv)
    if require_pipeline and not args.pipeline:
        cli.error("--pipeline is required: choose itsme, mitolooper, or both")
    pairs = engine.prepare_inputs(args, cli)
    if pairs is None:
        return 0
    if args.pipeline == "itsme":
        return run_itsme_only(args, pairs)
    return engine.run_mito(args, pairs, run_nuclear, resolve_commands)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError,RuntimeError,OSError,KeyError) as error:
        print(f"ERROR: {error}",file=sys.stderr)
        sys.exit(1)



