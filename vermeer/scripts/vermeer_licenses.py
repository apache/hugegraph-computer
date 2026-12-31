#!/usr/bin/env python3
#
# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements.  See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License.  You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
"""Collect license texts from the exact modules in the two Go executables."""
from pathlib import Path
import re
import subprocess
import sys


def go(root, *args):
    return subprocess.check_output(["go", *args], cwd=root, text=True)


DOCUMENT = re.compile(r"(license|copying|notice|patents)(?:[-_].+|\.(?:txt|md|rst))?", re.I)


def collect(path):
    return {f for f in path.iterdir() if f.is_file() and DOCUMENT.fullmatch(f.name)}


def linked_modules(root, executable):
    # Resolve only the target's linked modules, including notices in compiled subpackages.
    template = ('{{if .Module}}{{.Module.Path}}|{{.Module.Version}}|{{.Module.Dir}}|'
                '{{.Dir}}|{{if .Module.Replace}}replace{{end}}{{end}}')
    rows = go(root, "list", "-mod=readonly", "-deps", "-f", template, ".")
    linked = {tuple(line.split()[1:3]) for line in go(root, "version", "-m", executable).splitlines()
              if line.startswith("\tdep\t")}
    if not linked:
        raise ValueError(f"No module metadata in {executable}")
    found = set()
    for row in rows.splitlines():
        if not row:
            continue
        module, version, base, package, replacement = row.split("|")
        if (module, version) not in linked:
            continue
        found.add((module, version))
        if replacement:
            # The pinned supervisord tag replaces its own module with ./.
            if module == "github.com/ochinchina/supervisord" and Path(base) == root:
                continue
            raise ValueError(f"Review replacement for {module}")
        yield module, version, Path(base), Path(package)
    if found != linked:
        raise ValueError(f"Unresolved linked modules: {linked - found}")


def bundle(docs, supervisor):
    source = Path.cwd()
    goroot = Path(go(source, "env", "GOROOT").strip())
    modules = {("Go runtime", go(source, "env", "GOVERSION").strip(), goroot): {goroot}}
    for root, name in [(source, "vermeer"), (supervisor, "supervisord")]:
        for module, version, base, package in linked_modules(root, docs / name):
            package.relative_to(base)
            dirs = modules.setdefault((module, version, base), {base})
            while package not in dirs:
                dirs.add(package)
                package = package.parent

    with (docs / "LICENSE").open("a", encoding="utf-8") as index, \
            (docs / "NOTICE").open("a", encoding="utf-8") as notice, \
            (docs / "licenses/LICENSE-Go.txt").open("x", encoding="utf-8") as texts:
        print("\nGo components and their license texts in licenses/LICENSE-Go.txt", file=index)
        for (module, version, base), dirs in sorted(modules.items()):
            label = f"{module} {version}"
            files = collect(base)
            if not any(f.name.lower().startswith(("license", "copying")) for f in files):
                raise ValueError(f"Missing license for {label}")
            if (base / "licenses").is_dir():
                dirs.add(base / "licenses")
            for directory in dirs - {base}:
                files.update(collect(directory))
            print(label, file=index)
            for f in sorted(files):
                text = f.read_text(encoding="utf-8")
                if not text.strip():
                    raise ValueError(f"Empty license for {label}")
                dest = notice if f.name.lower().startswith("notice") else texts
                print(f"\n--- {label} / {f.relative_to(base)} ---\n{text}", file=dest)
                if "Mozilla Public License" in text:
                    escaped = re.sub("[A-Z]", lambda m: "!" + m[0].lower(), module)
                    print(f"Source: https://proxy.golang.org/{escaped}/@v/{version}.zip", file=index)


if __name__ == "__main__":
    bundle(*(Path(arg).resolve() for arg in sys.argv[1:]))
