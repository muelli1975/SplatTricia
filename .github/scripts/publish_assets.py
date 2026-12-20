"""Verify staged release assets and replace the recorded public files."""
import hashlib
import json
import os
import re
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
assert {path.name for path in replacements} == set(plan['replace']) <= set(original)
pending = {}
retired = {}
promoted = {}
old_body = release["body"] or ""
# Replace only the hash cell in each of the three named package rows.
assert tag == "v1.0"
new_body = old_body
for name in sorted(name for name in original if name.endswith(".zip")):
    url = f"https://github.com/{repo}/releases/download/{tag}/{name}"
    prefix = f"| [{name}]({url}) | `"
    before = original[name]["digest"].split(":")[1]
    after = digest(folder/name).split(":")[1] if (folder/name).is_file() else before
    row = re.compile("^" + re.escape(prefix + before + "` |") + "(?=\r?$)", re.MULTILINE)
    assert len(row.findall(new_body)) == 1, name
    new_body = row.sub(lambda _: prefix + after + "` |", new_body)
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
    final = assets(release["id"])
    for path in replacements:
        verify(final[path.name], digest(path))
    for name in original.keys() - pending.keys():
        verify(final[name], original[name]["digest"])
    current = api(f"releases/{release['id']}")
    assert current["body"] == old_body
    if new_body != old_body:
        api(f"releases/{release['id']}", "-X", "PATCH", "-f", f"body={new_body}")
    assert api(f"releases/{release['id']}")["body"] == new_body
except BaseException:
    if new_body != old_body and api(f"releases/{release['id']}")["body"] == new_body:
        api(f"releases/{release['id']}", "-X", "PATCH", "-f", f"body={old_body}")
    for name, new in reversed(list(promoted.items())):
        rename(new, name + ".pending-" + commit)
    for name, old in reversed(list(retired.items())):
        rename(old, name)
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

assert (api(f"releases/{release['id']}")["body"] or "") == new_body
