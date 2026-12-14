# 极简探针 Agent：额外 Linux 架构构建与安装

这是针对 [monitor-probe/agent](https://github.com/monitor-probe/agent) 的**非官方**附加构建，不替换官方 Hub，也不改变 Hub 的数字签名校验。

**入口：** [项目首页](README.md) · [Linux 最新 Release](https://github.com/xtch123/agent/releases/latest) · [校验文件](https://github.com/xtch123/agent/releases/latest/download/SHA256SUMS) · [Linux 构建记录](https://github.com/xtch123/agent/actions/workflows/extra-linux.yml)

## 覆盖范围

官方上游只发布 Linux x86_64 和 AArch64。此 Fork 通过 `.github/workflows/extra-linux.yml` 自动尝试以下额外目标：

| 组别 | Rust targets | 状态 |
|---|---|---|
| ARMv7（独角鲸 NAT 优先） | armv7-unknown-linux-musleabihf / musleabi | 优先构建，hard-float 失败阻止 Release |
| ARMv6/ARMv5 | arm-unknown-linux-musleabihf / musleabi、armv5te-unknown-linux-musleabi | 尝试 |
| x86 32 位 | i686-unknown-linux-musl、i586-unknown-linux-musl | i686 已构建；原生 ring 受 SSE2 限制；OpenSSL 实验通过 |
| 其他 64 位 | riscv64gc、loongarch64、powerpc64le、powerpc64 | 尝试 |
| 实验性 | MIPS/MIPSEL/MIPS64/MIPS64EL/S390x（musl） | Tier 3，官方 Rust 无预编译标准库；另行实验 |

**注意：编译成功 ≠ 实机验证通过。** Linux 发行版（Debian/Alpine/OpenWrt）与 CPU 架构是两个维度。容器中监控数据可能来自宿主机的 `/proc`，不一定是购买的容器配额。Windows、macOS、FreeBSD 不在本扩展内，它们需要不同的采集器代码。

## 低级别目标兼容性实验

2026-12-14：正式 [extra-v1.3.1](https://github.com/xtch123/agent/releases/tag/extra-v1.3.1) 已成功构建 10 种架构。剩余目标不应通过降低安全标准或伪装架构来发布。

- MIPS 四种目标与 s390x musl：使用独立的 [Experimental Linux Actions](https://github.com/xtch123/agent/actions/workflows/experimental-linux.yml)，使用按 OCI digest 锁定的镜像自带 nightly 与 CRT，并以 `-Z build-std=std,panic_abort` 重建匹配的 Rust 标准库。[第七轮实验](https://github.com/xtch123/agent/actions/runs/49202209142) 五种目标均通过静态链接与 QEMU 启动并上传产物，但 MIPSEL 存在软/硬浮点 ABI 混用警告，旧产物仅供诊断，暂不建议运行；后续构建遇到该警告将拒绝分发二进制。 独立 [MIPSEL soft-float 实验](https://github.com/xtch123/agent/actions/workflows/experimental-mipsel-softfloat.yml) 使用固定提交的 musl-cross-make 源码构建真正的软浮点 GCC/musl 工具链，检查 ELF 浮点 ABI，并使用 QEMU 24Kc（无 FPU）验证 Agent 启动及 Rust/C 浮点参数和返回值传递；在通过全部验收前不提供可用产物。锁文件审计、静态链接检查和 QEMU 版本启动测试通过后才上传短期 Actions 实验产物；不创建正式 Release、不改变 Latest、不参与安装器自动升级。实验使用的 nightly 与正式构建工具链不同；测试通过也不代表实机或 TLS 全功能验证完成。
- i586：当前上游使用的 ring 0.17.14 要求 SSE/SSE2，而原始 Pentium/i586 不具备这些指令。强制开启 SSE2 不能恢复真正的 i586 兼容性；已有 i686 构建供具备相应指令集的机器使用。独立 [i586 OpenSSL 实验](https://github.com/xtch123/agent/actions/runs/49198575487) 已通过静态编译、QEMU Pentium 启动、独立 TLS 1.2/1.3 探针的可信证书及错误主机名验证，并上传实验产物；尚未验证完整 Agent 与 Hub 的 TLS 会话或实体 Pentium，也未进入正式 Release。
- 正式发布仍使用上游锁定 Rust 工具链与 Cargo.lock，保留安全审计、ARMv7 强制构建和现有安全修订版本规则。

## 更新来源

每次触发时读取官方仓库的最新 Release tag，然后直接检出 `monitor-probe/agent` 对应 tag 进行构建，**与 Fork 的 main 是否同步无关**。默认每天检查，也支持 Actions 里的 Run workflow。成功的产物自动发布到本 Fork 的 `extra-vX.Y.Z` Release，配套 `SHA256SUMS`。已发布该版本则跳过。遇到上游暂未发布修复的安全漏洞，可在 `security/extra-vX.Y.Z-security.N/` 提供经过审查的 `Cargo.lock` 和原始上游锁文件 Git blob SHA（`upstream-lock.sha`），按数字选择最大安全修订号 N，重新构建同一上游版本并发布独立安全修订（例如 `extra-v1.3.0-security.1`）；不覆盖历史 Release。构建前审计实际锁文件，安全修订保留上一版已发布的所有架构。2026-12-07 修订升级 serde_json 至 1.0.157（RUSTSEC-2026-0649、0650），pin-project-lite 至 0.2.19。

发布的额外架构二进制没有官方 Ed25519 签名，不能作为官方 Hub 的 `/agent/ARCH` 签名文件。这也是为什么单独从 Fork 的 Release 下载。

## 安装（ARMv7 Alpine NAT）

首先在 Hub 创建节点取得 URL 和 Token。只在 NAT 小鸡执行下列命令（**Token 不要截图公开**）：

```sh
apk add --no-cache curl
curl -fsSL https://raw.githubusercontent.com/xtch123/agent/main/scripts/install-extra.sh -o install-extra.sh
sh install-extra.sh --server https://YOUR_HUB --token YOUR_NODE_TOKEN --iface eth0
```

前提：Fork Actions 已成功生成 Release，包含 `monitor-agent-armv7-unknown-linux-musleabihf`。

安装器会校验 GitHub Release 对应 SHA256，验证二进制能执行，保留凭据到 `/opt/monitor/agent.env`。当活动的 systemd/OpenRC 可用时配置服务，其他 Podman 容器则手动启动常驻进程并记录 PID。**没有 init 的容器不能确保重启后自启**，需要容器宿主侧启动钩子或可用的进程管理器。

如果 ARMv7 小鸡使用 soft-float ABI，需要显式 `--target armv7-unknown-linux-musleabi`，并确保其 Release 构建成功。

## 单台机器升级

```sh
curl -fsSL https://raw.githubusercontent.com/xtch123/agent/main/scripts/install-extra.sh -o install-extra.sh
sh install-extra.sh --upgrade
```

升级复用当前节点的 Hub 地址、Token、上报间隔和网卡设置，安装器拒绝替换不由其管理的官方 Agent。升级前验证下载包；失败时尝试恢复上一版二进制。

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
