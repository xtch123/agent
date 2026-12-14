# monitor-agent · 多架构扩展版

> 基于 [monitor-probe/agent](https://github.com/monitor-probe/agent) 的 Fork，补充官方未发布的 Linux 架构（ARMv7、x86 32 位、RISC-V 等），并在 [windows/](windows/) 独立维护基于 [Yeqingky/monitor-agent-win](https://github.com/Yeqingky/monitor-agent-win) 的 Windows x64 移植版。
> **Hub 和官方 x86_64 / ARM64 Agent 不需要替换**；非官方扩展包不具备官方签名，部署前请按需验证。

**快速导航：** [下载与版本](#downloads) · [Hub 升级](#hub-upgrade) · [官方 Linux Agent](#official-linux) · [扩展 Linux Agent](#extra-linux) · [Windows Agent](#windows-agent) · [构建与版本规则](#release-policy)

<a name="downloads"></a>

## 下载与版本

以下入口区分官方与本 Fork。徽章可能缓存，实际版本以 Release 中的资产为准。

[![Hub 最新发布](https://img.shields.io/github/v/release/monitor-probe/monitor?label=Hub%20%28official%29)](https://github.com/monitor-probe/monitor/releases/latest)
[![Linux Agent 最新发布](https://img.shields.io/github/v/release/monitor-probe/agent?label=Linux%20Agent%20%28official%29)](https://github.com/monitor-probe/agent/releases/latest)
[![额外 Linux 架构](https://img.shields.io/github/v/release/xtch123/agent?label=Linux%20Extra&display_name=tag)](https://github.com/xtch123/agent/releases/latest)

| 组件 | 下载入口 | 安装 / 升级 |
|---|---|---|
| 官方 Hub（主控） | [最新正式发布](https://github.com/monitor-probe/monitor/releases/latest) · [全部版本](https://github.com/monitor-probe/monitor/releases) | [升级 Hub](#hub-upgrade) |
| 官方 Linux Agent（x86_64、ARM64） | [最新正式发布](https://github.com/monitor-probe/agent/releases/latest) · [全部版本](https://github.com/monitor-probe/agent/releases) | [升级官方 Agent](#official-linux) |
| 本 Fork Linux 扩展（ARMv7 等） | [最新扩展版及全部资产](https://github.com/xtch123/agent/releases/latest) · [SHA256SUMS](https://github.com/xtch123/agent/releases/latest/download/SHA256SUMS) | [扩展版指南](README-EXTRA.md) |
| 本 Fork Windows x64 | [v1.3.0-security.1（已发布）](https://github.com/xtch123/agent/releases/tag/windows-v1.3.0-security.1) · [全部版本](https://github.com/xtch123/agent/releases) | [Windows 下载与安装](WINDOWS-EXTRA.md) |

> Windows 和 Linux 共用 Release 列表。仓库的 Latest 始终指向 Linux，不适用于 Windows；Windows 请选择基础版本最高、同基础版本安全修订号最大的正式 windows-v*，不要选择 legacy-* 归档。GitHub 的 releases?q=... 不作为下载入口。已安装版本请在对应主机或 Hub 查看。

**安全修订（2026-12-07）：** serde_json 升级至 1.0.157，修复 RUSTSEC-2026-0649、0650；同时更新已撤回的 pin-project-lite。Windows 与额外 Linux 分别使用 `windows-v1.3.0-security.1`、`extra-v1.3.0-security.1`，Agent 上报仍为 v1.3.0。替代 Windows 版本已发布；先前误命名的 Windows v1.3.1 已归档为 [legacy-windows-v1.3.1](https://github.com/xtch123/agent/releases/tag/legacy-windows-v1.3.1)（Pre-release），保留原始产物，旧标签已释放，未来官方正式 v1.3.1 可正常发布。此处的固定安全修订链接是已验证的历史下载入口，未来升级请查看全部版本。以实际 Release 构建结果为准，官方 Linux 节点仍由官方升级流程负责。

**v1.3.0 系列：** Windows 移植已改为在本仓库独立维护，包含 CPU/Load 两位小数、capabilities/sticky 上报优化（需要支持该能力的 Hub，例如 1.6.0），未声明能力的旧 Hub 仍接收完整报告。Windows 发布须通过 GNU 构建、Clippy、原生测试及产物上传下载校验，实际服务兼容性仍需实机验证。

## 常用更新指令（收藏这里）

<a name="hub-upgrade"></a>

### 1. 升级 Hub（主控）

**方法 A：官方安装脚本部署的 Hub（systemd）**

在 **Hub 所在 Linux 服务器**执行，而不是在被监控的 Agent 节点上执行：

```bash
curl -fsSL https://github.com/monitor-probe/monitor/releases/latest/download/install-hub.sh -o install-hub.sh
sudo sh install-hub.sh
```

有交互终端时，菜单选择 **「1 安装 / 升级」**。官方脚本会复用原数据库、监听端口和 `--site` 设置，升级失败时尝试回滚；**不要用 `--purge`**，它会删除数据库。服务日志：`sudo journalctl -u monitor-hub -n 50 --no-pager`。

**方法 B：Docker Compose 部署的 Hub**

在原来的 `compose.yaml` 所在目录执行（以下假定 Compose 服务名为 `monitor`）：

```bash
docker compose pull monitor
docker compose up -d monitor
```

确保原有 `/data` 卷/目录挂载未变。实际服务名不是 `monitor` 时请替换。若使用 `docker run` 部署，则拉取原来使用的镜像，再按**原有端口、环境变量和数据卷挂载**重建容器，不要丢失 `/data`：

```bash
docker pull ghcr.io/monitor-probe/monitor:latest
# 如果原来用的是 Docker Hub 镜像，则改拉：docker pull stqfdyr/monitor:latest
```

详细操作：[Hub 官方安装脚本](https://github.com/monitor-probe/monitor/blob/main/install-hub.sh) · [官方 Docker 升级文档](https://monitor-document.pages.dev/install/docker)。

<a name="official-linux"></a>

### 2. 升级官方 Linux Agent

**适用：** 官方 x86_64、ARM64 Agent，曾用 Hub 面板生成的官方脚本安装。

在**每台 Agent VPS**以 root 执行（把 `hub.example.com` 换成自己的 Hub 域名）：

```bash
curl -fsSL https://hub.example.com/install.sh | sh -s -- --upgrade
```

升级自动复用本机 Token、Hub 地址、统计网卡和上报间隔，不会创建新节点。官方 v1.3.0 升级时若原 Hub 使用远端明文 `http://`，须显式附加 `--insecure`；优先使用 HTTPS。普通用户可把管道右侧改成 `sudo sh -s -- --upgrade`；[官方批量升级说明](https://monitor-document.pages.dev/install/batch)。

<a name="extra-linux"></a>

### 3. 升级 ARMv7 等扩展 Linux Agent

**适用：** 已用本 Fork 的 `scripts/install-extra.sh` 安装的 ARMv7、i686 等额外架构；**不要用于替换官方 x86_64/ARM64 Agent**。

在对应 Linux 主机以 root 执行：

```bash
curl -fsSL https://raw.githubusercontent.com/xtch123/agent/main/scripts/install-extra.sh -o install-extra.sh
sh install-extra.sh --upgrade
```

首次安装或需要指定网卡请看 [README-EXTRA.md](README-EXTRA.md)。扩展版从本 Fork Linux 最新 Release 下载；如果运行在无 systemd/OpenRC 的容器中，重启后自启仍需容器侧单独配置。

<a name="windows-agent"></a>

### 4. 升级 Windows x64 Agent

从 [Windows 下载与安装指南](WINDOWS-EXTRA.md) 进入 [全部 Releases](https://github.com/xtch123/agent/releases)，选择最新有效的 `windows-v*`，下载 `monitor-agent-x86_64-pc-windows-gnu.exe`，核对该 Release 的 `SHA256SUMS`，然后在**管理员 PowerShell** 中进入 EXE 所在目录执行：

```powershell
.\monitor-agent-x86_64-pc-windows-gnu.exe install
```

已有服务时复用之前的配置和 Token；升级后用同一 EXE 执行 `status`，并在 Hub 确认节点恢复在线、版本及指标正常。**首次安装**则需要从 Hub 新建节点，执行：

```powershell
.\monitor-agent-x86_64-pc-windows-gnu.exe install --server https://hub.example.com --token YOUR_NODE_TOKEN
```

详情：[WINDOWS-EXTRA.md](WINDOWS-EXTRA.md)。

<a name="release-policy"></a>

## 自动构建与版本规则

| 构建流程 | 上游源码 | 本 Fork 发布名 | 触发/升级 |
|---|---|---|---|
| [Linux Extra Actions](https://github.com/xtch123/agent/actions/workflows/extra-linux.yml) | `monitor-probe/agent` 最新 Release tag | `extra-vX.Y.Z[-security.N]` | 每天检查，16 种架构及兼容性验收全部通过后才发布 |
| [Windows Actions](https://github.com/xtch123/agent/actions/workflows/extra-windows.yml) | 本仓库 `windows/` 的 Cargo.toml / 锁定源码 | `windows-vX.Y.Z[-security.N]` | PR 验证，main 更新后构建发布，定时补漏 |
| [安全审计](https://github.com/xtch123/agent/actions/workflows/audit.yml) | 主分支及实际已发布锁文件 | — | 每日及发布后审计 |
| [CI](https://github.com/xtch123/agent/actions/workflows/ci.yml) | 本仓库源码 | — | 格式、Clippy、测试与 Hub 联调 |

**两条发布线独立，但基础版本号必须对应官方上游 Release。** Linux 自动跟随官方 Release；Windows 审查并移植官方改动后更新 `windows/Cargo.toml` 与锁文件，并将 `windows/security-revision` 重置为新基础版本和 0。仅依赖安全修复时保留基础版本，递增 GitHub Release 后缀 `-security.N`（如 `.1`、`.2`）；不抢占未来官方版本号。本 Fork 的 GitHub **Latest 始终留给 `extra-v*` Linux Release**，以保证 Linux 安装器使用的 `releases/latest/download` 不会误下载 Windows 文件。

Linux 仅构建/兼容性修订使用 `-compat.N`，例如 `extra-v1.3.1-compat.1`（不覆盖已有 10 架构版，也不冒充新的上游版本或安全修复）。新版本需审查 i586 专用依赖锁，所有 16 种架构须通过静态链接及 QEMU 启动等验证。正式包提供两份实际依赖锁、`BUILD-INFO` 与 `SHA256SUMS`；若依赖审计或任意架构失败，保留上一版 Latest，不发布不完整的包。具体兼容性与安装器说明见 [扩展版指南](README-EXTRA.md)。

安全修订和兼容性修订均不会改变 Agent 向 Hub 上报的基础版本，因此 Hub 显示 v1.3.0 不能证明已经安装安全修订；请通过实际下载的 Release、二进制 SHA256 和本机运行状态核实。

注意：**GitHub Actions 自动构建发布 ≠ 各主机上的 Agent 自动升级**。各主机仍需按上述命令手动升级。Windows x64 移植版和额外 Linux 架构为**非官方、未签名构建**；CI 成功不代表所有真实机器均已验证通过。

---

## 官方 Linux Agent 使用说明（保留原 README）

以下保留上游 Linux Agent 的原始使用说明。**新增的 Windows 和扩展架构安装、升级以本页上方内容为准。**

[monitor](https://github.com/monitor-probe/monitor) 的 Linux agent。采集本机指标，经 WebSocket 上报 hub。

静态链接单文件，无运行时依赖，常驻内存数 MB。

### 特性

- 直接读 `/proc`、`/sys/class/net` 与 `statvfs`，不依赖 sysinfo
- 内存对齐 `free(1)` 的 used 列，磁盘对齐 `df(1)` 的 Used 列
- 无状态：不写文件，不保存跨重启的数据，流量累加由 hub 负责
- token 走 `Authorization` 头，不进反向代理的 access log
- 非回环地址拒绝明文 `ws://`

### 安装

在 hub 的面板添加节点，复制生成的命令在目标主机执行：

```bash
curl -fsSL https://your-hub/install.sh | sh -s -- --server https://your-hub --token <token>
```

安装脚本识别 systemd 与 OpenRC，二进制装到 `/opt/monitor/monitor-agent`，token 写入
`/opt/monitor/agent.env`（0600）——和 hub 同一个目录，那台机器上只有这一处要看。

### 运行

```bash
monitor-agent --server https://your-hub --token <token>
```

| 参数 | 默认 | 说明 |
|---|---|---|
| `--server` | 必填 | hub 地址，也可用 `MONITOR_SERVER` |
| `--token` | 必填 | 节点 token，也可用 `MONITOR_TOKEN` |
| `--interval` | 1 | 上报间隔（秒），1–3600 |
| `--iface` | 空 | 流量统计的网卡，逗号分隔，也可用 `MONITOR_IFACE`；见下 |

#### 统计哪些网卡的流量

默认规则是同一份线上的字节只数一次：lo、容器与虚拟机网卡、隧道不计；bond、网桥、VLAN、macvlan
这类叠在别的网卡上的设备也不计，只计它们底下的那块。除了按名字，还按内核给出的链路类型、`DEVTYPE`、
`lower_*` 链接和所属网桥判断，改过名的隧道、网桥，以及挂在网桥上的虚拟机 tap（如 libvirt 的 `vnet0`）
和容器 veth 同样认得出。PPPoE 只认 OpenWrt 的 `pppoe-wan`：pppd 拨号的
`ppp0` 默认照计，因为 LTE 拨号时它是唯一的链路，用 pppd 拨 PPPoE 的机器要用 `--iface` 指定。

转发流量的机器（软路由、桥接了软路由的宿主机）上，同一个包会经过两块真网卡，哪块面向运营商只有
使用者知道，这时用 `--iface`：

- `--iface eth1` 或 `--iface pppoe-wan`：只统计列出的网卡，写全名时内置规则不再生效
- `--iface -eth0`：从本来会计入的网卡里去掉一块（如软路由的 LAN 口），`-` 开头的都是排除，排除优先于列出。
  一批机器都有一块同名的内网网卡时，一条批量命令就能在每台上去掉它
- 只认完整的网卡名，不支持通配

启动时打印一行 `counting traffic on: ...`，列出此刻计入的网卡。所计网卡的集合一旦变化（改了 `--iface`、
网卡增减或被重新归类），上报的 `boot_id` 也跟着变，hub 重新对基线，不会把新旧两组读数之差记成流量。

### 上报字段

`src/collect.rs` 中的 `Facts` 与 `Metrics` 两个 struct 直接序列化为线上 JSON，是字段的权威定义。

- **`Facts`** 连接时上报一次：主机名、系统、内核、架构、虚拟化类型、CPU 型号与核数、内存与磁盘总量、本机 IPv4 / IPv6（每族一个，公网地址优先；IPv6 不取临时地址和已废弃地址）
- **`Metrics`** 每 `--interval` 秒上报：CPU、负载、内存、swap、磁盘、网卡收发速率与内核累计计数器、TCP / UDP 连接数、进程数、运行时间

`net_rx_total` / `net_tx_total` 为所计网卡的内核 lifetime 计数器之和，原样上报；`boot_id` 取自
`/proc/sys/kernel/random/boot_id`，后接 `/` 与所计网卡集合的摘要，标明这两个读数在哪段区间内可以相减，
是 hub 判定计数器重新开始的唯一依据，**不要删**。`iface` 回报当前的 `--iface`，供面板显示与预填。

连接 hub 时逐个尝试解析出的地址，除最后一个外每个限 5 秒。网卡上只有内网 IPv4（NAT）时先连 hub 的
IPv4：NAT 的公网地址不在网卡上，hub 只有看到一条 IPv4 连接才知道它。

协议说明见文档站的[架构与协议](https://monitor-document.pages.dev/dev/architecture)。

### 构建

需要 Rust stable。

```bash
cargo build --release
cargo test
cargo clippy --all-targets
```

发布产物为 musl 静态链接二进制，推送 `v*` tag 由 `.github/workflows/release.yml` 构建。

### 许可

MIT
