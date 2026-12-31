# AGENTS.md

Module guidance for `vermeer/` (Go 1.23+ in-memory graph computing platform).
For user documentation and configuration reference, see [README.md](README.md) and [Makefile](Makefile).

## Key relationships

```text
main.go (--env=<name> → config/<name>.ini; dispatches on run_mode)
  ├─ master (apps/master/)   services/ HTTP, workers/ gRPC, graphs/, tasks/ bl/ schedules/
  └─ worker (apps/worker/, apps/compute/)   executes load/compute tasks; gRPC (apps/protos/)

algorithms/     registers AlgorithmMaker impls in Algorithms via init()
apps/graphio/   registers GraphLoadMaker impls in LoadMakers via init()
                hugegraph.go: PD QueryPartitions → Store ScanPartition → HTTP write
ui/ → make generate-assets → asset/assets_vfsdata.go (embedded for non-dev builds)
```

## Build, run and test

Prerequisites: Go 1.23+ (see [go.mod](go.mod)), `curl`, and `unzip`. Run commands from `vermeer/`:

```bash
make init                                  # download supervisord/protoc + UI assets + go mod download
make                                       # generate assets and build ./vermeer
make build-linux-amd64                     # cross-compile (also: make build-linux-arm64)
make generate-assets                       # regenerate asset/assets_vfsdata.go from ui/
go build -tags=dev                         # dev build without embedded assets
make clean                                 # remove binary and generated assets (clean-all removes tools)

./vermeer --env=master                     # or: ./vermeer.sh start master
./vermeer --env=worker                     # or: ./vermeer.sh start worker

go test -tags=vermeer_test -v -mode=algorithms  # modes: algorithms, function, scheduler
```

Regenerate protobuf code after editing `apps/protos/*.proto` (`make init` downloads `protoc`):

```bash
go install google.golang.org/protobuf/cmd/protoc-gen-go@v1.28.0
go install google.golang.org/grpc/cmd/protoc-gen-go-grpc@v1.2.0
platform=linux64  # or osxm1
tools/protoc/$platform/protoc -I apps/protos -I tools/protoc/$platform/include \
  --go-grpc_out=apps/protos --go_out=apps/protos apps/protos/*.proto
```

## Key entry points

| Area | Files |
|---|---|
| Entry point & flags | [main.go](main.go) |
| Algorithm API & registry | [apps/compute/api.go](apps/compute/api.go), [algorithms/algorithms.go](algorithms/algorithms.go) |
| Loaders & HugeGraph I/O | [apps/graphio/load_graph.go](apps/graphio/load_graph.go), [apps/graphio/hugegraph.go](apps/graphio/hugegraph.go) |
| Master HTTP / tasks / workers | [apps/master/services/http_master.go](apps/master/services/http_master.go), [apps/master/tasks/tasks.go](apps/master/tasks/tasks.go), [apps/master/workers/workers.go](apps/master/workers/workers.go) |
| Master scheduler | [apps/master/bl/scheduler_bl.go](apps/master/bl/scheduler_bl.go) |
| Config templates | [config/master.ini](config/master.ini), [config/worker.ini](config/worker.ini) |
| Build & tests | [Makefile](Makefile), [vermeer_test.go](vermeer_test.go), [vermeer_test.sh](vermeer_test.sh) |

## Conventions and pitfalls

- **Algorithm API**: Implement `compute.AlgorithmMaker` plus `WorkerComputer` / `MasterComputer` from
  [apps/compute/api.go](apps/compute/api.go) (embed the `*Base` structs; see [algorithms/pagerank.go](algorithms/pagerank.go))
  and append to `Algorithms` in `init()`. [README.md](README.md) shows a conceptual snippet, not the real interface.
- **Loaders**: Register `graphio.GraphLoadMaker` implementations in `LoadMakers` via `init()`.
- **Configuration**: `--env=<name>` loads `config/<name>.ini` (or an absolute path when starting with `/`).
  Defaults: master `http_peer=0.0.0.0:6688`, `grpc_peer=0.0.0.0:6689`, `task_parallel_num`;
  worker `http_peer=0.0.0.0:6788`, `grpc_peer=0.0.0.0:6789`, `master_peer` (must match master `grpc_peer`).
  Leave `worker_group` unset for the shared pool; see [README.md](README.md) for group rules.
- **UI assets**: Run `make generate-assets` after changing `ui/`. [asset/asset.go](asset/asset.go) reads `../ui/ui`
  under tag `dev` (used by `go generate`); [asset/asset_dev_ui.go](asset/asset_dev_ui.go) serves `ui/ui/` under `dev_ui`.
- **Protobuf headers**: Check generated `.pb.go` files after `protoc` and remove any stray license headers.
- **Memory**: Graphs live in worker memory with no disk spilling; size worker RAM to 2-3x the graph size.
- **Tests**: Suites require `-tags=vermeer_test` and live services. Pass `-master`, `-worker01`/`02`/`03`,
  `-auth`, `-user`, `-space`, and `-factor` as defined in [vermeer_test.go](vermeer_test.go).
