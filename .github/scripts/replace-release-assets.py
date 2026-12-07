"""Verify staged release assets and replace the recorded public files."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

repo = os.environ["GITHUB_REPOSITORY"]
commit = os.environ["GITHUB_SHA"][:12]
tag, plan_file, package_folder = sys.argv[1:]
plan = json.loads(Path(plan_file).read_text(encoding="utf-8"))
folder = Path(package_folder)

def gh(*args):
    return subprocess.check_output(["gh", *map(str, args)], text=True, encoding="utf-8").strip()

def api(endpoint, *args):
    result = gh("api", *args, f"repos/{repo}/{endpoint}")
    return json.loads(result) if result else None

def digest(path):
    with path.open("rb") as stream:
        return "sha256:" + hashlib.file_digest(stream, "sha256").hexdigest()

def assets(release_id):
    return {entry["name"]: entry for entry in api(f"releases/{release_id}/assets?per_page=100")}

def rename(asset, name):
    return api(f'releases/assets/{asset["id"]}', "-X", "PATCH", "-f", f"name={name}")

def delete(asset):
    api(f'releases/assets/{asset["id"]}', "-X", "DELETE")

def set_notes(release_id, body_file):
    api(f"releases/{release_id}", "-X", "PATCH", "-F", f"body=@{body_file}")

def verify(asset, expected):
    if asset.get("state") != "uploaded" or asset.get("digest") != expected:
        raise RuntimeError(f"GitHub could not verify the digest of {asset['name']}.")

release = api(f"releases/tags/{tag}")
assert release["id"] == plan["id"] and not release["draft"] and not release["immutable"]
original = assets(release["id"])
assert set(original) == set(plan["assets"])
for name, expected in plan["assets"].items():
    verify(original[name], expected)

replacements = sorted(path for path in folder.iterdir() if path.is_file())
assert replacements
assert all(path.name in original for path in replacements)
pending = {}
retired = {}
promoted = {}
old_body = release["body"] or ""
body = old_body
for path in replacements:
    previous = original[path.name]["digest"].split(":", 1)[1]
    body = body.replace(previous, digest(path).split(":", 1)[1])
for path, content in ((Path("original-release-notes.md"), old_body), (Path("updated-release-notes.md"), body)):
    path.write_text(content, encoding="utf-8")
notes_changed = False

temporary = folder.parent / "release-stage"
temporary.mkdir()
try:
    for source in replacements:
        proposed = temporary / (source.name + ".pending-" + commit)
        if proposed.name in assets(release["id"]):
            raise RuntimeError(f"Staging name already exists: {proposed.name}")
        shutil.copyfile(source, proposed)
        try:
            gh("release", "upload", tag, proposed, "--repo", repo)
        finally:
            found = assets(release["id"]).get(proposed.name)
            if found:
                pending[source.name] = found
        verify(pending[source.name], digest(source))

    same = assets(release["id"])
    assert all(same[name]["id"] == old["id"] and same[name]["digest"] == old["digest"]
               for name, old in original.items())
    assert (api(f"releases/{release['id']}")["body"] or "") == old_body
    for name in pending:
        backup = name + ".previous-" + commit
        rename(original[name], backup)
        retired[name] = original[name]
        rename(pending[name], name)
        promoted[name] = pending[name]
    if body != old_body:
        notes_changed = True
        set_notes(release["id"], "updated-release-notes.md")
    final = assets(release["id"])
    for path in replacements:
        verify(final[path.name], digest(path))
    for name in original.keys() - pending.keys():
        verify(final[name], original[name]["digest"])
except BaseException:
    for name, new in reversed(list(promoted.items())):
        rename(new, name + ".pending-" + commit)
    for name, old in reversed(list(retired.items())):
        rename(old, name)
    if notes_changed:
        set_notes(release["id"], "original-release-notes.md")
    for new in pending.values():
        delete(new)
    raise

for old in retired.values():
    delete(old)

final = assets(release["id"])
assert set(final) == set(original)
for path in replacements:
    verify(final[path.name], digest(path))
print(json.dumps({path.name: final[path.name]["digest"] for path in replacements}, indent=2))
