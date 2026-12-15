#!/usr/bin/env python3
"""live.py: the published site (main + the open PRs labelled `live`) plus your own unpublished work, built
locally and rebuilt while you write.

    python3 -I research/tools/live.py [--once] [--no-prs | --only N [N...]] [--port 8017] [--dist DIR]
                                      [--no-serve] [--no-fonts] [--no-fetch]

It builds, in a temporary worktree outside the repository (your own tree and index are never touched):
  origin/main
  + every open PR labelled `live` (from `gh`; PRs from forks are left out), merged in number order
    (`--only N...`: these PRs instead, labelled or not; `--no-prs`: none)
  + a snapshot of your working tree as it is (tracked and untracked files, not the ignored ones).
A PR that conflicts is left out (and said); when your snapshot conflicts, the files are listed and the last
good state stays. The pages the PRs change say "Em andamento: PR #N" (generator --wip).

Then it runs the generator watch mode on that worktree and serves the site at http://localhost:PORT/
(`--no-serve`: it only says how to serve it). Every ~2 s it looks at your tree: when it changed, the merge
is made again and the generator rebuilds. `--once` builds once (generator --check) and exits.
Ctrl-C stops everything and removes the worktree (the built site stays in DIST).
Network: only git (fetch from origin) and gh. A change to the generator itself needs a restart.
"""

import argparse, functools, http.server, json, os, shutil, signal, subprocess, sys, tempfile, threading, time
from pathlib import Path

LABEL = "live"
POLL = 2.0
WHO = ["-c", "user.name=live.py", "-c", "user.email=live@localhost"]


def run(args, cwd=None, env=None, check=True):
    p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(args)}:\n{p.stderr.strip() or p.stdout.strip()}")
    return p


class Repo:
    def __init__(self, path):
        self.path = path

    def git(self, *args, env=None, check=True):
        return run(["git", "-c", "core.quotepath=off", *args], cwd=self.path, env=env, check=check)

    def out(self, *args, **kw):
        return self.git(*args, **kw).stdout.strip()


def say(msg):
    print(f"[live] {msg}", flush=True)


# --- the PRs ------------------------------------------------------------------------------------------------

FIELDS = "number,title,url,headRefName,headRefOid,isCrossRepository"


def list_prs(repo, args):
    """the PRs to merge: [{number, title, url, ...}], in number order, no forks"""
    if args.no_prs:
        return []
    if args.only:
        prs = [json.loads(run(["gh", "pr", "view", str(n), "--json", FIELDS], cwd=repo.path).stdout) for n in args.only]
    else:
        prs = json.loads(run(["gh", "pr", "list", "--label", LABEL, "--state", "open", "--limit", "200",
                              "--json", FIELDS], cwd=repo.path).stdout)
    keep = []
    for pr in sorted(prs, key=lambda p: p["number"]):
        if pr.get("isCrossRepository"):
            say(f"PR #{pr['number']} is from a fork: left out")
        else:
            keep.append(pr)
    return keep


def fetch(repo, prs, offline):
    """origin/main and refs/live/N (the head of PR N); without network, what was fetched before"""
    if not offline:
        specs = ["+refs/heads/main:refs/remotes/origin/main"] + [f"+refs/pull/{p['number']}/head:refs/live/{p['number']}" for p in prs]
        p = repo.git("fetch", "--quiet", "origin", *specs, check=False)
        if p.returncode != 0:
            say(f"fetch failed, using what was fetched before:\n{p.stderr.strip()}")
    usable = []
    for pr in prs:
        if repo.git("rev-parse", "-q", "--verify", f"refs/live/{pr['number']}^{{commit}}", check=False).returncode == 0:
            usable.append(pr)
        else:
            say(f"PR #{pr['number']}: its head was never fetched, left out")
    return usable


# --- merging, without touching any worktree ------------------------------------------------------------------

def merge(repo, ours, theirs, message):
    """(commit, None) for the merge of two commits, or (None, [conflicting files])"""
    p = repo.git("merge-tree", "--write-tree", "--name-only", "--no-messages", ours, theirs, check=False)
    lines = p.stdout.splitlines()
    if p.returncode == 1:
        return None, [l for l in lines[1:] if l]
    if p.returncode != 0:
        raise RuntimeError(f"git merge-tree {ours} {theirs}: {p.stderr.strip()}")
    tree = lines[0]
    if tree == repo.out("rev-parse", f"{ours}^{{tree}}"):
        return ours, None                       # nothing new: keep the history short
    return repo.out(*WHO, "commit-tree", tree, "-p", ours, "-p", theirs, "-m", message), None


def merge_prs(repo, prs):
    """origin/main + the PRs: (the commit, the PRs merged)"""
    head = repo.out("rev-parse", "refs/remotes/origin/main")
    say(f"origin/main {head[:8]}")
    merged = []
    for pr in prs:
        n = pr["number"]
        c, conflicts = merge(repo, head, f"refs/live/{n}", f"live: merge PR #{n}")
        if c is None:
            say(f"PR #{n} ({pr['title']}) conflicts, left out: {', '.join(conflicts)}")
            continue
        say(f"PR #{n} ({pr['title']}) merged")
        head = c
        merged.append(pr)
    return head, merged


def wip_map(repo, prs):
    """the content files each PR changes since it left main: {path in content/: [{number, title, url}]}"""
    wip = {}
    for pr in prs:
        n = pr["number"]
        base = repo.out("merge-base", "refs/remotes/origin/main", f"refs/live/{n}")
        for f in repo.out("diff", "--name-only", base, f"refs/live/{n}", "--", "content/").splitlines():
            wip.setdefault(f.removeprefix("content/"), []).append({"number": n, "title": pr["title"], "url": pr["url"]})
    return wip


class Snapshot:
    """your working tree as a tree object, made with a temporary index (a copy of yours, so only the changed
    files are read again): untracked files are in, ignored ones are out, your index is never written"""

    def __init__(self, repo, tmp):
        self.repo, self.index = repo, tmp / "index"
        self.parent = repo.out("rev-parse", "HEAD")
        mine = Path(repo.out("rev-parse", "--path-format=absolute", "--git-path", "index"))
        if mine.exists():
            shutil.copyfile(mine, self.index)

    def tree(self):
        env = dict(os.environ, GIT_INDEX_FILE=str(self.index))
        self.repo.git("add", "-A", env=env)
        return self.repo.out("write-tree", env=env)

    def commit(self, tree):
        # your HEAD may have moved (a commit, a checkout): the snapshot is a child of the HEAD of now
        self.parent = self.repo.out("rev-parse", "HEAD")
        return self.repo.out(*WHO, "commit-tree", tree, "-p", self.parent, "-m", "live: the working tree")


# --- the program ---------------------------------------------------------------------------------------------

BUILDING = """<!DOCTYPE html><html lang="pt-br"><head><meta charset="utf-8"><meta http-equiv="refresh" content="3">
<title>construindo o site…</title><style>body{font-family:sans-serif;margin:4rem auto;max-width:32rem;color:#555;line-height:1.5}</style>
</head><body><p><b>Construindo o site…</b> a página abre sozinha quando o primeiro build terminar.</p>
<p><i>Building the site… this page reloads by itself when the first build is done.</i></p></body></html>"""


def serve(dist, port, started):
    """a static server on dist; until the first build of this run is done (dist/pt-br/index.html written after
    `started`), a page that is not there yet answers "construindo o site…" and reloads itself (Cauê, 2026-12-14)"""
    built = lambda: (dist / "pt-br" / "index.html").exists() and (dist / "pt-br" / "index.html").stat().st_mtime >= started

    class Handler(http.server.SimpleHTTPRequestHandler):
        def send_error(self, code, message=None, explain=None):
            if code == 404 and not built():
                body = BUILDING.encode("utf-8")
                self.send_response(503)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
                return
            super().send_error(code, message, explain)

        def log_message(self, *a):
            pass

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=str(dist)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--once", action="store_true", help="build once (generator --check) and exit")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--no-prs", action="store_true", help="no PR: origin/main + your tree")
    g.add_argument("--only", type=int, nargs="+", metavar="N", help="merge these PRs (labelled or not) instead of the live ones")
    ap.add_argument("--port", type=int, default=8017, help="the port to serve the site on (default 8017)")
    ap.add_argument("--dist", type=Path, help="where to write the site (default: a temporary folder, kept at the end)")
    ap.add_argument("--no-serve", action="store_true", help="do not serve the site, only say how")
    ap.add_argument("--no-fonts", action="store_true", help="do not subset the fonts (faster; new characters may be drawn by another font)")
    ap.add_argument("--no-fetch", action="store_true", help="do not fetch: use origin/main and the PR heads fetched before")
    args = ap.parse_args()

    top = run(["git", "rev-parse", "--show-toplevel"]).stdout.strip()
    repo = Repo(top)
    tmp = Path(tempfile.mkdtemp(prefix="yijing-live-"))
    dist = (args.dist or tmp / "dist").resolve()
    wt = tmp / "tree"
    wip_file = tmp / "wip.json"
    children = []

    def stop(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, stop)

    try:
        prs = fetch(repo, list_prs(repo, args), args.no_fetch)
        others, merged = merge_prs(repo, prs)
        wip_file.write_text(json.dumps(wip_map(repo, merged), ensure_ascii=False, indent=1), encoding="utf-8")

        snap = Snapshot(repo, tmp)
        tree = snap.tree()
        good, conflicts = merge(repo, others, snap.commit(tree), "live: merge the working tree")
        if good is None:
            say(f"your tree conflicts with the others, it is left out: {', '.join(conflicts)}")
            good = others
        repo.git("worktree", "add", "--quiet", "--detach", str(wt), good)
        say(f"worktree {wt}")

        env = dict(os.environ)
        env.setdefault("CARGO_TARGET_DIR", str(Path(top) / "generator" / "target"))
        gen = ["cargo", "run", "--quiet", "--", "--dist", str(dist), "--wip", str(wip_file)] + (["--no-fonts"] if args.no_fonts else [])
        if args.once:
            code = subprocess.run(gen + ["--check"], cwd=wt / "generator", env=env).returncode
            say(f"serve it with: python3 -m http.server {args.port} -b 127.0.0.1 -d '{dist}'")
            return code

        started = time.time() - 1
        children.append(subprocess.Popen(gen, cwd=wt / "generator", env=env))
        if args.no_serve:
            say(f"serve it with: python3 -m http.server {args.port} -b 127.0.0.1 -d '{dist}'")
        else:
            dist.mkdir(parents=True, exist_ok=True)
            serve(dist, args.port, started)
            say(f"serving http://localhost:{args.port}/pt-br/index.html")
        say("watching your tree (Ctrl-C to stop)")

        last_tree, last_head, last_conflicts = tree, snap.parent, None
        while True:
            time.sleep(POLL)
            if children[0].poll() is not None:
                say("the generator stopped")
                return children[0].returncode or 1
            tree = snap.tree()
            head = repo.out("rev-parse", "HEAD")
            if tree == last_tree and head == last_head:
                continue
            last_tree, last_head = tree, head
            c, conflicts = merge(repo, others, snap.commit(tree), "live: merge the working tree")
            if c is None:
                if conflicts != last_conflicts:
                    say(f"your tree conflicts with the others, the last good state stays: {', '.join(conflicts)}")
                last_conflicts = conflicts
                continue
            last_conflicts = None
            if repo.out("rev-parse", f"{c}^{{tree}}") != repo.out("rev-parse", f"{good}^{{tree}}"):
                # only the files that differ are written, so the watcher rebuilds once
                Repo(wt).git("reset", "--quiet", "--hard", c)
                good = c
                say("your changes are in")
    except KeyboardInterrupt:
        return 0
    except RuntimeError as e:
        say(f"error: {e}")
        return 1
    finally:
        for ch in children:
            ch.terminate()
        for ch in children:
            try:
                ch.wait(timeout=10)
            except subprocess.TimeoutExpired:
                ch.kill()
        if wt.exists():
            repo.git("worktree", "remove", "--force", str(wt), check=False)
        repo.git("worktree", "prune", check=False)
        say(f"the site stays in {dist}")


if __name__ == "__main__":
    sys.exit(main())
