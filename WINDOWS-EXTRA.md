# Windows x64 Agent（非官方扩展）

本 Fork 的 **Linux** 附加架构继续从 [monitor-probe/agent](https://github.com/monitor-probe/agent) 官方 Release 源码构建。**Windows x64** 从本仓库 `windows/` 构建，基于 [Yeqingky/monitor-agent-win](https://github.com/Yeqingky/monitor-agent-win) v1.2.3 独立维护，保留原作者的 MIT 许可和署名。

该 Windows Agent 使用 Windows API 采集数据、Windows Service 管理后台运行；不是将 Linux 版直接交叉编译。使用之前应阅读 Windows 项目 README 和免责声明，特别是其作者注明代码由 AI 生成。

**入口：** [项目首页](README.md) · [全部 Releases](https://github.com/xtch123/agent/releases) · [Windows 构建记录](https://github.com/xtch123/agent/actions/workflows/extra-windows.yml) · [安全审计](https://github.com/xtch123/agent/actions/workflows/audit.yml) · [Windows 源码](windows/)

**已发布的 v1.3.0 安全修订：** [Release](https://github.com/xtch123/agent/releases/tag/windows-v1.3.0-security.1) · [EXE](https://github.com/xtch123/agent/releases/download/windows-v1.3.0-security.1/monitor-agent-x86_64-pc-windows-gnu.exe) · [SHA256SUMS](https://github.com/xtch123/agent/releases/download/windows-v1.3.0-security.1/SHA256SUMS)。这是固定版本链接，后续新版请从上方全部 Releases 选择。

## 更新策略（Linux / Windows 完全独立）

| 类型 | 独立上游 | 你的 GitHub Release 命名 | 更新条件 |
|---|---|---|---|
| Linux 附加架构（如 ARMv7） | [monitor-probe/agent](https://github.com/monitor-probe/agent) | `extra-vX.Y.Z` | 官方 Linux Agent 有新版本 |
| Windows x64 | 本仓库 `windows/` | `windows-vX.Y.Z` | 本地移植并提升版本 |

- `.github/workflows/extra-linux.yml` 和 `.github/workflows/extra-windows.yml` 分别运行；Linux 每日检查官方上游，Windows 在 PR 验证、main 提交及定时任务中检查本地版本。
- **两条发布线可独立跟进，但基础版本必须对应官方上游版本。** 安全修订只增加 Release 后缀 `-security.N`，不增加 Agent 上报版本；Windows 源码更新不等于新 EXE 已发布。
- Windows 构建执行 `cargo fmt`、`cargo check`、Clippy 及 Windows runner 上的原生单元测试，并验证构建产物上传下载后的字节一致性，通过后才发布 `monitor-agent-x86_64-pc-windows-gnu.exe` 与 `SHA256SUMS`。
- Windows Release 通过 `--latest=false` 发布，**不会夺走 Linux 的 Latest 标记**。Linux 安装器继续使用 `releases/latest/download`，仍然从 Linux Release 取文件。
- Windows 发布失败不会阻塞 Linux，反之亦然。Windows 已发布相同版本时不会反复编译（PR 始终验证）。
- 旧 `extra-v1.2.3` 中已经附带的 Windows EXE 作为历史文件原样保留。今后的 Windows 新版本只发布到 `windows-v*`。
- **Hub 协议兼容性要单独验证**：版本独立不代表任意不同版本组合都一定兼容。
- 两种额外架构均是非官方、未签名构建，不改变官方 Hub 签名验证，也不会更新/替换 Hub。
- Windows 目前只覆盖 x64（amd64），Windows x86 和 ARM64 不在当前构建范围。

## v1.3.0 移植说明

- 同步官方 v1.3.0 的 CPU/Load 舍入、capabilities/sticky 协商、地址过滤、错误日志与共同依赖更新。
- Hub 未声明 sticky 时完整上报；重连重新建立报告基线。Linux 专属 ZFS/overlay 修复不适用于 Windows。
- 保留服务安装与现有配置；发布前运行 Windows 原生单元测试，真实服务与 Hub 联调仍需实机检查。

## v1.3.0-security.1 安全修订（2026-12-07 / 08）

- 仅升级锁定依赖：serde_json 1.0.157（RUSTSEC-2026-0649、0650）及 pin-project-lite 0.2.19；不改变 Hub 协议或服务配置。
- 新增构建前依赖安全审计，保留既有格式、Clippy、GNU 编译和 Windows 原生测试。
- Agent 上报版本仍为 v1.3.0；GitHub Release 后缀由 `windows/security-revision` 指定。后续安全修订递增 N，正式上游升级时将基础版本更新并重置 N=0。
- 请以实际发布的 `windows-v1.3.0-security.1` 及校验和为准；旧版 EXE 不会自动升级。此前误命名的 `windows-v1.3.1` 已归档为 [legacy-windows-v1.3.1](https://github.com/xtch123/agent/releases/tag/legacy-windows-v1.3.1)（Pre-release），原始文件不变，旧标签已删除，为未来官方 v1.3.1 留出命名空间。

## 安装 Windows 节点

1. 在极简探针 Hub 后台创建一个节点，复制 Hub 的 HTTPS URL 和节点 Token。
2. 前往 [全部 Releases](https://github.com/xtch123/agent/releases)，选择基础版本最高且安全修订号最大的正式 `windows-vX.Y.Z` 或 `windows-vX.Y.Z-security.N`，展开 Assets，下载 `monitor-agent-x86_64-pc-windows-gnu.exe` 和 `SHA256SUMS`。不要选 `extra-*` 或 `legacy-*`，也不要通过 `releases/latest` 下载 Windows。归档版本只供历史追溯，不用于新部署。
3. 检查 SHA256（在 PowerShell 中执行 `Get-FileHash .\monitor-agent-x86_64-pc-windows-gnu.exe -Algorithm SHA256`，与 SHA256SUMS 中对应文件的值比较）。
4. **以管理员身份**启动 PowerShell，进入下载目录后运行：

```powershell
.\monitor-agent-x86_64-pc-windows-gnu.exe install --server https://YOUR-HUB --token YOUR-NODE-TOKEN
```

如果只希望统计物理以太网，追加 `--iface "以太网"`（Windows 的实际适配器名称可能不同，可用 `Get-NetAdapter` 查看）。

安装器会把 EXE 复制到 `%ProgramData%\monitor-agent\monitor-agent.exe`，把配置保存为限制访问权限的配置文件，并创建延迟自动启动的 Windows Service。

查看服务：
```powershell
.\monitor-agent-x86_64-pc-windows-gnu.exe status
```

## 升级 Windows 节点

按上面的 [安装 Windows 节点](#安装-windows-节点) 下载正确的正式 Release 的新版 EXE、核对校验和，再在管理员 PowerShell 中运行：

```powershell
.\monitor-agent-x86_64-pc-windows-gnu.exe install
```

同一服务名的升级沿用 Windows 本机保存的配置；无需重新填写 Token。安全修订的 Agent 上报基础版本不变，不能只凭 Hub 上的版本号判断是否已安装安全修订。**Windows 的 Agent 不会因为 Fork 出了新 Release 就自动在电脑上升级**，仍需到 Windows 主机运行命令。

## 支持边界

- Hub 继续使用官方版本；Windows 版使用相同 `/api/agent/ws` WebSocket 和 `hello`、`report`、`ping.result` 消息。
- 原有 Linux ARMv7 等发布和安装器不受影响。
- CI 检查包括交叉编译及 Windows 原生单元测试，但无法证明 Windows 实机的采样准确、开机自启或兼容所有 Windows 版本；首次部署请实机核实。
- EXE 目前未进行 Windows Authenticode 代码签名；SHA256 只能检验与 Release 文件是否一致，不等同于来源签名。
