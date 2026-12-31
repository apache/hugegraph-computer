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
import subprocess
import sys


def go(root, *args):
    return subprocess.check_output(["go", *args], cwd=root, text=True)


def bundle(docs, supervisor):
    source = Path.cwd()
    license_dir = docs / "licenses"
    goroot = Path(go(source, "env", "GOROOT").strip())
    modules = {("Go runtime", go(source, "env", "GOVERSION").strip()): goroot}
    for root, name in [(source, "vermeer"), (supervisor, "supervisord")]:
        paths = go(root, "list", "-mod=readonly", "-deps", "-f",
                   "{{with .Module}}{{.Path}} {{.Version}} {{.Dir}}{{end}}", ".")
        lookup = {tuple(row.split(" ", 2)[:2]): Path(row.split(" ", 2)[2])
                  for row in paths.splitlines() if row}
        deps = [line.split()[1:3] for line in go(root, "version", "-m", docs / name).splitlines()
                if line.startswith("\tdep\t")]
        if not deps:
            raise ValueError(f"No module metadata in {name}")
        for module, version in deps:
            path = lookup[module, version]
            # v0.6.9 replaces its own module with ./, covered by LICENSE-supervisord.
            if module == "github.com/ochinchina/supervisord" and path == supervisor:
                continue
            modules[module, version] = path
        print(f"{name}: {len(deps)} linked module records")

    with (docs / "LICENSE").open("a") as index, (docs / "NOTICE").open("a") as notice, \
            (license_dir / "LICENSE-Go.txt").open("x") as texts:
        print("\nGo components and their license texts in licenses/LICENSE-Go.txt", file=index)
        for (module, version), path in sorted(modules.items()):
            label = f"{module} {version}"
            files = sorted(f for f in path.iterdir() if f.is_file() and
                           f.name.lower().startswith(("license", "copying", "notice")))
            if not any(f.name.lower().startswith(("license", "copying")) for f in files):
                raise ValueError(f"Missing license for {label}")
            print(label, file=index)
            for f in files + sorted((path / "licenses").glob("LICENSE*")):
                text = f.read_text()
                if not text.strip():
                    raise ValueError(f"Empty license for {label}")
                dest = notice if f.name.lower().startswith("notice") else texts
                print(f"\n--- {label} / {f.name} ---\n{text}", file=dest)
                if "Mozilla Public License" in text:
                    print(f"Source: https://{module}/tree/{version}", file=index)


if __name__ == "__main__":
    bundle(*(Path(arg).resolve() for arg in sys.argv[1:]))
