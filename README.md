# Stash AdBlock 每日转换

上游为 [mingforge/ios-rules](https://github.com/mingforge/ios-rules) 的 [AdBlock.yaml](https://raw.githubusercontent.com/mingforge/ios-rules/main/rule/Stash/AdBlock.yaml)。使用或再发布请遵守上游及其数据源的许可要求。

## 首次部署

在 GitHub 创建一个空仓库（不初始化 README）。示例订阅地址要求仓库公开可读。请勿提交含节点密码、订阅令牌的个人配置。公开发布前请确认上游允许再分发。私有仓库需要自行配置受认证的订阅或独立托管。

在 Mac 解压后进入能看到 convert.py 的目录，替换仓库地址后执行以下命令。git add 会包含隐藏的 .github 目录。

```bash
git init -b main
git add .github convert.py README.md stash.example.yaml rules
git commit -m "Set up Stash AdBlock daily conversion"
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin main
```

首次推送、修改脚本或工作流时自动运行。也可以在 Actions → Update Stash AdBlock → Run workflow 手动运行，选择默认分支。每天北京时间 09:17 计划运行，平台调度可能延迟。GitHub Actions 必须启用，默认分支需允许 GITHUB_TOKEN 写入。无需额外密钥。若分支保护禁止机器人推送，请使用允许自动提交的独立规则仓库。

## 接入 Stash

打开成功运行的 Summary，复制自动填好仓库地址的 YAML。也可手动替换 stash.example.yaml 里的 OWNER/REPO/main。将三个定义合并进已有 rule-providers，将三条拦截规则放在明确的放行例外之后、一般直连和代理规则及 MATCH 之前。移除旧的 AdBlock 引用，避免重复加载。保留原 dns 和代理配置。先在浏览器验证三个订阅 URL 返回的是含 payload 的文件。

Stash 每 86400 秒检查一次，首次可手动更新规则集。示例的 IP 规则带 no-resolve，避免为广告 IP 匹配主动查 DNS，可能漏掉仅依赖解析后 IP 才能拦截的请求。如需原始 IP 匹配行为，删除最后的 ,no-resolve。

## 转换与验证

用 Python 3.10+ 标准库读取上游的单行 YAML 列表。DOMAIN 保持精确，DOMAIN-SUFFIX 加 +.，DOMAIN-KEYWORD 保留原表达式，IP-CIDR 和 IP-CIDR6 校验后输出网段。每组按首次出现顺序去重。只在规则内容变化时提交三个文件。上游更改格式、出现未知类型、TOTAL 缺失或不符、分组为空时停止发布，在 Actions 日志中查看错误。已有订阅继续读取上次提交。

本地可运行 `python3 convert.py /path/to/AdBlock.yaml --out rules`。压缩包附带的初始结果来自上游 2026-12-26 07:44:54 版本。
