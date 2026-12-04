#!/usr/bin/python3 -I
"""pgrep for the lab's sandbox: the real /usr/bin/pgrep, minus the calling process and its ancestors.

Why: agents wait with `until ! pgrep -f NAME; do sleep N; done`. With -f the
pattern is searched in whole command lines, and the waiting shell's own command line contains NAME, so the loop always
finds itself and never ends; a session cannot end while one of its background commands runs. Excluding the caller and its
ancestors, and other shells that themselves run pgrep (a second wait on the same name), makes `pgrep -f NAME` mean what
the agent intends: is a process other than the waits running NAME.

Behaviour: every option is passed to the real pgrep, except the output options -l, -a, -c (and --list-name, --list-full,
--count), which this wrapper applies itself after filtering. Exit status: 0 if a process remains, 1 if none, as pgrep's;
errors of the real pgrep (status 2, 3) are passed through."""
import os, subprocess, sys

REAL = "/usr/bin/pgrep"
VALUE_LETTERS = set("dgGPstuUF")          # short options that take a value


def ancestors():
    out, p = set(), os.getpid()
    while p >= 1 and p not in out:            # up to and including PID 1 (the sandbox's init, whose command line holds the session's)
        out.add(p)
        if p == 1: break
        try: p = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
        except Exception: break
    return out


def main(argv):
    show_name = show_full = count = False; delim = "\n"; args = []; i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--list-name",): show_name = True
        elif a in ("--list-full",): show_full = True
        elif a in ("--count",): count = True
        elif a.startswith("--delimiter="): delim = a.split("=", 1)[1]
        elif a == "--delimiter" and i + 1 < len(argv): delim = argv[i + 1]; i += 1
        elif a == "--": args += argv[i:]; break
        elif a.startswith("-") and not a.startswith("--") and len(a) > 1:
            letters = a[1:]; keep = ""; j = 0
            while j < len(letters):
                c = letters[j]
                if c in VALUE_LETTERS:                       # the rest of the word (or the next word) is its value
                    rest = letters[j + 1:]
                    if rest: val = rest
                    else:
                        val = argv[i + 1] if i + 1 < len(argv) else ""; i += 1
                    if c == "d": delim = val
                    else:
                        if keep: args.append("-" + keep); keep = ""
                        args += ["-" + c, val]
                    break
                if c == "l": show_name = True
                elif c == "a": show_full = True
                elif c == "c": count = True
                else: keep += c
                j += 1
            if keep: args.append("-" + keep)
        else: args.append(a)
        i += 1
    r = subprocess.run([REAL] + args, capture_output=True, text=True)
    if r.returncode not in (0, 1):
        sys.stderr.write(r.stderr); return r.returncode
    skip = ancestors()

    def waiter(p):   # another shell that itself runs pgrep (a second wait loop on the same name) is not what is waited for
        try: return b"pgrep" in open(f"/proc/{p}/cmdline", "rb").read()
        except Exception: return False
    pids = [int(x) for x in r.stdout.split() if x.isdigit() and int(x) not in skip and not waiter(int(x))]
    if count: print(len(pids))
    else:
        lines = []
        for p in pids:
            if show_full:
                try: c = open(f"/proc/{p}/cmdline", "rb").read().replace(b"\0", b" ").decode("utf-8", "replace").strip()
                except Exception: c = ""
                lines.append(f"{p} {c}")
            elif show_name:
                try: c = open(f"/proc/{p}/comm").read().strip()
                except Exception: c = ""
                lines.append(f"{p} {c}")
            else: lines.append(str(p))
        if lines: sys.stdout.write(delim.join(lines) + "\n")
    return 0 if pids else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
