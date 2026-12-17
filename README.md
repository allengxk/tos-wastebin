# wastebin for TOS 7 (Docker)

[wastebin](https://github.com/matze/wastebin) 的 TerraMaster TOS 7 Docker 适配包。wastebin 是一个极简、快速的 pastebin（代码/文本片段分享），Rust 编写、单容器、低资源占用。

## 应用信息

| 项 | 值 |
|---|---|
| 应用 | wastebin |
| 上游 | https://github.com/matze/wastebin |
| 上游版本 | 3.9.0 |
| 上游许可证 | MIT（Copyright 2022 Matthias Vogelgesang） |
| 适配架构 | x86_64 |
| App ID | `wastebin` |
| 容器端口 | 8088 |
| 数据目录 | `/data`（`WASTEBIN_DATABASE_PATH=/data/state.db`） |
| 运行用户 | 非 root（UID/GID 10001） |
| 镜像 | `quxfoo/wastebin:3.9.0`（Docker Hub，官方构建脚本发布） |

## 目录结构

```
arch/x86_64/
├── config.ini           # 应用元数据（JSON）
├── docker-compose.yml   # 容器编排配置
├── wastebin.lang        # 26 语言多语言文件
└── wastebin.svg         # 应用图标（自生成中性图标）
scripts/pack.py          # 确定性打包脚本（四文件校验 + tar.gz + SHA256）
release/x86_64/
├── wastebin.tar.gz      # 提交包（四文件）
└── wastebin.tar.gz.sha256
```

## 构建

```bash
# 打包（在 arch/x86_64 目录生成确定性 tar.gz + SHA256）
python3 scripts/pack.py pack \
  --source arch/x86_64 \
  --app-id wastebin \
  --out release/x86_64/wastebin.tar.gz

# 校验
python3 scripts/pack.py verify \
  --archive release/x86_64/wastebin.tar.gz \
  --app-id wastebin
```

## 安装到 TOS 7

1. 在 TOS App Center 安装并启用 DockerEngine。
2. 提交 `wastebin.tar.gz` 到开发者平台（或经 App Center 安装）。
3. 安装后通过 `http://<NAS_IP>:8088` 访问。

## 许可证与署名

- **上游软件 wastebin**：MIT License，版权归 Matthias Vogelgesang 所有，见 `LICENSE`。
- **本适配包**：仅包含 TOS 平台要求的四文件与打包脚本，按上游 MIT 许可再分发，保留上游版权声明。
- 图标为自生成中性图标，不复制上游商标图形。

## 支持

- 上游 Issue：https://github.com/matze/wastebin/issues
- 适配问题：https://github.com/allengxk/tos-wastebin/issues
