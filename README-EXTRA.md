# 极简探针 Agent：额外 Linux 架构构建与安装

这是针对 [monitor-probe/agent](https://github.com/monitor-probe/agent) 的**非官方**附加构建，不替换官方 Hub，也不改变 Hub 的数字签名校验。

**入口：** [项目首页](README.md) · [Linux 最新 Release](https://github.com/xtch123/agent/releases/latest) · [校验文件](https://github.com/xtch123/agent/releases/latest/download/SHA256SUMS) · [Linux 构建记录](https://github.com/xtch123/agent/actions/workflows/extra-linux.yml)

## 覆盖范围

官方上游发布 Linux x86_64 和 AArch64。本 Fork 的统一构建流水线要求以下 **16 个扩展目标全部通过**，才允许发布新的完整扩展版。

| 组别 | Rust targets | 兼容性验收 |
|---|---|---|
| ARMv7 | armv7-unknown-linux-musleabihf / armv7-unknown-linux-musleabi | 静态链接、QEMU 启动 |
| ARMv6 | arm-unknown-linux-musleabihf / arm-unknown-linux-musleabi | 静态链接、QEMU 启动 |
| ARMv5TE | armv5te-unknown-linux-musleabi | 静态链接、QEMU 启动 |
| x86 32 位 | i686-unknown-linux-musl / i586-unknown-linux-musl | i586 使用独立 OpenSSL TLS 后端，原始 Pentium 模拟验证 |
| 其他 64 位 | riscv64gc-unknown-linux-musl、loongarch64-unknown-linux-musl、powerpc64le-unknown-linux-musl、powerpc64-unknown-linux-musl | 静态链接、QEMU 启动 |
| MIPS | mips-unknown-linux-musl、mipsel-unknown-linux-musl、mips64-unknown-linux-muslabi64、mips64el-unknown-linux-muslabi64 | nightly / 匹配 CRT；MIPSEL 使用真正的 soft-float GCC / musl，QEMU 24Kc 无 FPU 验收 |
| s390x | s390x-unknown-linux-musl | nightly、静态链接、QEMU 启动 |

**请以 [Linux 最新 Release](https://github.com/xtch123/agent/releases/latest) 中实际存在的资产为准。** 原有 extra-v1.3.1 是历史 10 架构版；16 架构候选已在 [统一验收 #2](https://github.com/xtch123/agent/actions/runs/49213218505) 通过。新增锁定依赖、安装器及发布流程还须通过最新流水线后才能发布兼容性修订。候选产物不是正式 Release。

**注意：QEMU 与静态链接验收不等于所有实机长期运行测试。** Linux 发行版（Debian/Alpine/OpenWrt）与 CPU 架构是两个维度。容器中的监控数据可能来自宿主机的 `/proc`，不一定是容器配额。Windows、macOS、FreeBSD 不在本扩展内。

## 构建与兼容性

- 常规目标使用上游 Rust 工具链和经过审计的锁文件；RISC-V、LoongArch、PowerPC64 大端明确启用静态 CRT。所有目标都检查 ELF 运行时解释器和共享库依赖。
- MIPS/S390x 采用镜像摘要锁定的 nightly 和匹配 CRT，重建 Rust 标准库；MIPSEL 单独使用 soft-float GCC 12.4、Binutils 2.44、musl 1.2.5，验证 Rust 与 C 浮点 ABI，并在无 FPU 的 24Kc 上启动。已验证工具链缓存可复用。
- i586 不强行启用 SSE2；使用已审查的 OpenSSL provider 及独立 Cargo.lock。原始 Pentium QEMU 启动、TLS 1.2/1.3 的可信证书与错误主机名探针为必要测试；真实 Agent 与本地 Hub 上报和拒绝不可信证书也纳入流水线。独立 TLS 探针不等于正式二进制与公开可信 HTTPS Hub 的完整实机测试。
- 新版或安全修订需要先审查并提交对应的 `compat/i586/extra-vX.Y.Z[-security.N]/Cargo.lock`。缺少已审查锁文件、构建失败、审计失败或产物不足 16 个时，自动发布停止，保留旧 Latest；不会无提示降级为部分架构发布。
- 正式发布包包含 16 个二进制、`SHA256SUMS`、`Cargo.upstream.lock`、`Cargo.i586.lock`、`BUILD-INFO`。上游源码提交和两份依赖锁可追溯，定期审计实际发布的依赖。

## 更新来源与版本

每天检查官方最新 Release，也可手动运行 [Extra Linux architectures](https://github.com/xtch123/agent/actions/workflows/extra-linux.yml)。以官方 tag 对应的源码提交为构建输入，而不是本 Fork 的 main 源码。只有 main 上全部验收成功后才允许创建新的正式 Release；其他分支只生成候选包。

常规版本为 `extra-vX.Y.Z`。依赖安全更新沿用 `-security.N`；仅构建或兼容性改动使用 `-compat.N`（若同时存在安全修订则追加在其后）。例如 `extra-v1.3.1-compat.1` 用于保留已发布的旧 10 架构版而不覆盖历史资产，Agent 上报仍为 1.3.1。版本与锁文件规则由 `scripts/release-version.py` 管理，兼容性修订标记位于 `release/<lock-tag>/compat-revision`。已发布 tag 不覆盖。新版本未通过全部测试时继续保留上一版。

发布的附加架构二进制没有官方 Ed25519 签名，不可替换官方 Hub 的签名文件，也不改变官方签名验证。

## 安装（ARMv7 Alpine NAT）

首先在 Hub 创建节点取得 URL 和 Token。只在 NAT 小鸡执行下列命令（**Token 不要截图公开**）：

```sh
apk add --no-cache curl
curl -fsSL https://raw.githubusercontent.com/xtch123/agent/main/scripts/install-extra.sh -o install-extra.sh
sh install-extra.sh --server https://YOUR_HUB --token YOUR_NODE_TOKEN --iface eth0
```

前提：Fork Actions 已成功生成 Release，包含 `monitor-agent-armv7-unknown-linux-musleabihf`。

安装器会校验 GitHub Release 对应 SHA256，验证二进制能执行，保留凭据到 `/opt/monitor/agent.env`。当活动的 systemd/OpenRC 可用时配置服务，其他 Podman 容器则手动启动常驻进程并记录 PID。**没有 init 的容器不能确保重启后自启**，需要容器宿主侧启动钩子或可用的进程管理器。

安装前可以不带 root 权限查询自动选择的目标（不下载、不写文件、不启动服务）：

```sh
sh install-extra.sh --print-target
```

ARMv7/ARMv6 默认 hard-float，若 CPU 不支持对应 FPU 或明确需要 soft-float，请首次安装时分别指定 `--target armv7-unknown-linux-musleabi` 或 `--target arm-unknown-linux-musleabi`。MIPS 按实际用户空间 ELF 位数和字节序识别；无法识别时须指定目标。i386/i486 不会自动安装 i586。

## 单台机器升级

```sh
curl -fsSL https://raw.githubusercontent.com/xtch123/agent/main/scripts/install-extra.sh -o install-extra.sh
sh install-extra.sh --upgrade
```

升级复用当前节点的 Hub 地址、Token、上报间隔、网卡设置以及原来安装的 target（可以显式覆盖），安装器拒绝替换不由其管理的官方 Agent。升级前验证下载包；失败时尝试恢复上一版二进制。

你的普通 x86_64/AArch64 节点仍按官方 Hub 给出的升级命令处理，本 Fork 不管理它们。

## 运行验证

1. 查看 [Extra Linux architectures](https://github.com/xtch123/agent/actions/workflows/extra-linux.yml) 的执行结果。
2. 打开 [Linux 最新 Release](https://github.com/xtch123/agent/releases/latest)，确认所需架构文件和 `SHA256SUMS` 均存在。安全修订的 tag 带 `-security.N`。
3. 在小鸡执行 `uname -m`、`/opt/monitor/monitor-agent --help`，检查 Hub 节点是否上线。
4. 与机器 `free`、`df`、`/proc/net/dev` 逐项比较读数。
5. 手动重启容器，核实 Agent 是否自动恢复；不恢复则配置容器持久化启动。

## 安全

官方签名验证不应关闭。Fork 产物依赖于 GitHub 账户、Actions 和构建镜像的可信性；SHA256 提供文件一致性校验，不等于签名认证。对外公开 Fork 时不要把 Hub Token 提交进仓库。

## 与 Windows 构建的关系

Windows x64 使用独立的 [WINDOWS-EXTRA.md](WINDOWS-EXTRA.md) 和 `.github/workflows/extra-windows.yml`，产物发布为 `windows-vX.Y.Z`。Linux 额外架构继续发布 `extra-vX.Y.Z`，并保持为 GitHub 的 Latest Release，以保证本 Linux 安装器从 `releases/latest/download` 获取的仍然是 Linux 构建。两条更新线互不等待，Windows 新版本不覆盖 Linux Release。
