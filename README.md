# 皎月连串流助手

在 Windows 上同时使用 Clash Verge 的 TUN 和皎月连时，电脑可能已经登录皎月连，平板却提示“不支持的网络环境”。这个小工具从本机 Mihomo 的连接记录中识别皎月连发出的公网 IPv6 UDP 请求，临时把对应的单个地址加入 TUN 路由排除列表。

## 日常使用

1. 电脑上启动 Clash Verge，开启 TUN 和自动路由。启动 Sunshine，登录皎月连并开启组网服务。
2. 打开串流助手，看到“正在监测皎月连”后可最小化。0 条表示还没有添加临时路由。
3. 平板通过外网打开皎月连，连接电脑。第一次可能在学习地址时超时，等几秒后重试。连接成功后再打开 Moonlight。
4. 串流结束后点“停止并退出”。关闭窗口也会尝试清理临时路由。串流期间请保留窗口。

运行时无需 ADB。助手没有设置开机自启。

## 从源码运行

本仓库保留实测版源码。测试环境为 Windows、Python 3.12（带 Tkinter）、Mihomo v1.19.35 和皎月连 Windows v1.06。在仓库目录打开 PowerShell，执行以下命令。

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\pythonw.exe .\stream.pyw
~~~

如果目录或版本不同，请先核对以下设置。

- 源码中的 exe 默认指向 D:\natpierce-win-v1.06\natpierce.exe，需与实际进程路径完全一致。
- 默认使用 Clash Verge Rev 的 AppData 配置文件和唯一的 verge-mihomo-production- 命名管道，网卡名为 natpierce。其他发行版未验证。
- 测试电脑已单独配置皎月连登录和组网所需的 IPv4 直连例外。助手只处理动态 IPv6。如果电脑本身登录超时，请先检查登录服务器的连接路径。

## 生效范围与限制

- 助手临时把 Mihomo 的进程识别模式改为 always。它只筛选指定路径下皎月连进程的无域名 UDP 连接，目标为公网 IPv6，端口至少为 1024。最多维护 8 条 /128 路由。
- TUN 排除按目标地址生效。其他程序访问同一地址时也会直连。助手无法确认每个地址是否属于已配对设备。
- 皎月连网卡有接收流量时会统一续期。约 5 分钟没有接收流量后，助手尝试删除自己的临时路由。正常退出时尝试恢复进程识别设置。异常终止后如有残留，请重新加载原 Clash 配置。
- 本机配置仅供助手在运行时读取。不要提交代理订阅、控制密钥、设备截图或连接日志。
- 已在手机热点下观察到自动添加路由、重试后组网成功及 Sunshine 建立短时串流。更换公网地址、长时间游戏、切换订阅及客户端升级后的表现仍需验证。
## v1.0.0 Windows 发布包

从 [Releases](https://github.com/shortFisherman/NatPierce-Stream-Helper/releases/tag/v1.0.0) 下载 Windows ZIP，完整解压到当前用户可写的独立目录。先核对上文的皎月连路径。请勿把助手与不受信任的脚本放在一起。

**StartHelper.exe 是启动器，仍需安装 Python。** 它固定调用 C:\Program Files\Python312\pythonw.exe，运行同目录下的 stream.pyw。请在解压目录中用对应的 Python 安装依赖。

~~~powershell
& "C:\Program Files\Python312\python.exe" -m pip install --user -r requirements.txt
~~~

完成后可双击 StartHelper.exe，也可为它创建桌面快捷方式。若 Python 安装路径不同，使用上文虚拟环境命令直接启动脚本。启动器不会自动选择虚拟环境。

此版增加重复启动时唤起已有窗口、等待旧实例退出、启动错误提示和本地 startup.log。日志可能包含本地路径及异常信息，分享之前请先脱敏。

如需重新编译启动器，可在包含 .NET Framework 4.x 编译器的 Windows 环境中运行以下命令。

~~~powershell
& "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /out:StartHelper.exe .\StartHelper.cs
~~~

发布包附有 SHA-256 校验文件。可运行 Get-FileHash 核对下载内容。此项目为个人制作的辅助工具，与皎月连、Clash Verge、Sunshine 和 Moonlight 官方无隶属关系。
