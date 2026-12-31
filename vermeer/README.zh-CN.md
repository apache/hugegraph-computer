# Vermeer图计算平台

## 简介
Vermeer是一个基于内存的高性能分布式图计算平台，支持15+图算法。支持自定义算法扩展，支持自定义数据源接入。

## 在 Hubble 中运行 PageRank

![查看六个顶点的 PageRank 得分](../.github/assets/vermeer/03-vermeer-pagerank-results.png)

<details>
<summary>为已加载的图设置 PageRank 参数</summary>

![为已加载的图设置 PageRank 参数](../.github/assets/vermeer/01-vermeer-loaded-pagerank.png)

</details>

<details>
<summary>查看加载与计算任务的完成状态</summary>

![查看加载与计算任务的完成状态](../.github/assets/vermeer/02-vermeer-tasks-success.png)

</details>

## 基于 Docker 运行

拉取镜像
```
docker pull hugegraph/vermeer:latest
```

创建好本地配置文件，例如`~/master.ini`与`~/worker.ini`

基于docker运行，其中`--env`指定的是文件名称。
```
master: docker run -v ~/:/go/bin/config hugegraph/vermeer --env=master
worker: docker run -v ~/:/go/bin/config hugegraph/vermeer --env=worker
```

我们也提供了`docker-compose`文件，当创建好`~/master.ini`与`~/worker.ini`，将`worker.ini`中的`master_peer`修改为`172.20.0.10:6689`后，即可通过以下命令运行：
```
docker-compose up -d
```

## 运行

解压对应架构的 Linux 包并进入根目录。默认示例监听所有网卡且未启用认证。本机测试请按 [英文快速入门](README.md#option-2-binary-download) 绑定回环地址。

```
master: ./vermeer --env=master
worker: ./vermeer --env=worker
```

`--env` 指定 `config/` 目录中的配置文件名。单机首次运行时，保留 `worker.ini` 的默认配置，不设置 `worker_group`。
这样 Worker 会加入公共资源池，第一次加载图就能分配到 Worker。

使用专属工作组时，请在新 Worker 首次注册前显式设置组名，并将组分配给图空间或图。`default` 也是普通组名。
已注册的 Worker 重新连接时沿用 Master 保存的分组。若已有 Worker 无法接收任务，请先在 Master 上核对分组和资源分配。

```
./vermeer.sh start master
./vermeer.sh start worker
```
配置项在vermeer.sh中指定


## supervisord
可搭配supervisord使用，启动和停止服务，应用自动拉起、日志轮转等功能；

配置文件参考 config/supervisor.conf

````
# 启动 run as daemon
./supervisord -c config/supervisor.conf -d
````

## 从源码编译

### 环境要求
* Go 1.23 或更高版本
* `curl` 和 `unzip` 工具(用于下载依赖)
* 互联网连接(首次构建时需要)

### 快速开始

**推荐**: 使用 Makefile 进行构建:

```bash
# 首次设置(下载二进制依赖)
make init

# 构建 vermeer
make
```

**替代方案**: 使用构建脚本:

```bash
# AMD64 架构
./build.sh amd64

# ARM64 架构
./build.sh arm64
```

构建过程会自动:
1. 未指定架构时选择本机架构，目标系统为 Linux
2. 用 Git 获取固定版本的 supervisord 源码
3. 生成 Web UI 资源文件
4. 编译两个程序，用 Python 3 汇总许可材料，生成发行包到 `output/`

### 构建目标

```bash
make build              # 为当前平台构建
make build-linux-amd64  # 为 Linux AMD64 构建
make build-linux-arm64  # 为 Linux ARM64 构建
make clean              # 清理生成的文件
make help               # 显示所有可用目标
```

### 开发构建

如需在开发环境中热重载 Web UI:

```bash
go build -tags=dev
```

---

### Protobuf 开发

如需重新生成 protobuf 文件:

```bash
# 安装 protobuf Go 插件
go install google.golang.org/protobuf/cmd/protoc-gen-go@v1.28.0
go install google.golang.org/grpc/cmd/protoc-gen-go-grpc@v1.2.0

# 生成 protobuf 文件
# 在 vermeer/ 下运行，使用 make init 安装的同一版本编译器与头文件。Linux 上将 osxm1 换成 linux64。
tools/protoc/osxm1/protoc -I apps/protos -I tools/protoc/osxm1/include \
  --go-grpc_out=apps/protos --go_out=apps/protos apps/protos/*.proto
```

---



# 使用hubble平台
有三种搭建方式，参考https://hugegraph.apache.org/docs/quickstart/hugegraph-hubble/

Use Docker (Convenient for Test/Dev)
Download the Toolchain binary package
Source code compilation
