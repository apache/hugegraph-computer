#!/usr/bin/env bash
#
# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements.  See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License.  You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
#! /bin/bash
set -euo pipefail
cd "$(dirname "$0")"
arch=${1:-$(go env GOHOSTARCH)}
[[ $arch == amd64 || $arch == arm64 ]] || { echo "Expected amd64 or arm64" >&2; exit 1; }
version=$(awk -F '"' '/^const Version[[:space:]]/ {print $2}' apps/version/version.go)
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
name="apache-hugegraph-vermeer-linux-$arch-$version"
mkdir -p output
work=$(mktemp -d "$PWD/output/.stage.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
root="$work/$name"
mkdir "$root"

# Build the same supervisord release from source so its Go module records are available.
ref=06e8ed8679a06a9df067950a010b6f3f8c6cb5fb # v0.6.9
git init -q "$work/supervisor"
git -C "$work/supervisor" fetch -q --depth=1 https://github.com/ochinchina/supervisord.git "$ref"
git -C "$work/supervisor" checkout -q --detach "$ref"
cmp release-docs/licenses/LICENSE-supervisord.txt "$work/supervisor/LICENSE"

make generate-assets
export CGO_ENABLED=0 GOOS=linux GOARCH="$arch"
go build -mod=readonly -trimpath -buildvcs=false -o "$root/vermeer" .
(cd "$work/supervisor" && go build -mod=readonly -trimpath -buildvcs=false -o "$root/supervisord" .)
cp -R config release-docs/{LICENSE,NOTICE,licenses} README.md README.zh-CN.md vermeer.sh mem_supervisor.sh "$root/"
rm -f "$root/config/afs_client.conf"
chmod +x "$root/vermeer.sh"
python3 scripts/vermeer_licenses.py "$root" "$work/supervisor"
tar -C "$work" -czf "$work/$name.tar.gz" "$name"
mv "$work/$name.tar.gz" output/
