/**
 * 选项说明中文对照（键为 mitmweb 从 /options 拿到的英文 help 原文，空白已折叠）。
 * 由 web/build-zh 维护；新增选项未翻译时自动回退英文。
 */
export const OPTION_ZH: Record<string, string> = {
    "Add all certificates of the upstream server to the certificate chain that will be served to the proxy client, as extras.":
        "把上游服务器的所有证书附加到发给代理客户端的证书链中。",
    "Opposite of --ignore-hosts.": "与 --ignore-hosts 相反的规则。",
    "Strip out request headers that might cause the server to return 304-not-modified.":
        "剥离可能导致服务器返回 304 Not Modified 的请求标头。",
    "Try to convince servers to send us un-compressed data.": "尽量让服务器返回未压缩的数据。",
    "Block connections from public IP addresses.": "阻止来自公网 IP 地址的连接。",
    'Block matching requests and return an empty response with the specified HTTP status. Option syntax is "/flow-filter/status-code", where flow-filter describes which requests this rule should be applied to and status-code is the HTTP status code to return for blocked requests. The separator ("/" in the example) can be any character. Setting a non-standard status code of 444 will close the connection without sending a response.':
        '拦截匹配的请求并返回指定状态码的空响应。语法为“/过滤表达式/状态码”，其中过滤表达式描述规则作用于哪些请求，状态码是拦截时返回的 HTTP 状态码；分隔符（示例中的“/”）可用任意字符。把状态码设为 444 会在不发送响应的情况下直接关闭连接。',
    "Block connections from local (private) IP addresses. This option does not affect loopback addresses (connections from the local machine), which are always permitted.":
        "阻止来自本地（私有）IP 地址的连接。该选项不影响回环地址（本机发起的连接），回环地址始终允许。",
    "Byte size limit of HTTP request and response bodies. Understands k/m/g suffixes, i.e. 3m for 3 megabytes.":
        "HTTP 请求与响应正文的字节上限。支持 k/m/g 后缀，例如 3m 表示 3 兆字节。",
    "Passphrase for decrypting the private key provided in the --cert option. Note that passing cert_passphrase on the command line makes your passphrase visible in your system's process list. Specify it in config.yaml to avoid this.":
        "用于解密 --cert 选项所提供私钥的密码。注意：在命令行传入 cert_passphrase 会让密码出现在系统的进程列表中，建议写进 config.yaml。",
    'SSL certificates of the form "[domain=]path". The domain may include a wildcard, and is equal to "*" if not specified. The file at path is a certificate in PEM format. If a private key is included in the PEM, it is used, else the default key in the conf dir is used. The PEM file should contain the full certificate chain, with the leaf certificate as the first entry.':
        'SSL 证书，格式为“[域名=]路径”。域名可含通配符，不写等同于“*”。路径指向 PEM 格式证书；若 PEM 内含私钥则使用之，否则用配置目录里的默认私钥。PEM 文件应包含完整证书链，叶子证书排第一。',
    "Set supported ciphers for client <-> mitmproxy connections using OpenSSL syntax.":
        "用 OpenSSL 语法设置客户端 ↔ mitmproxy 连接支持的加密套件。",
    "Set supported ciphers for mitmproxy <-> server connections using OpenSSL syntax.":
        "用 OpenSSL 语法设置 mitmproxy ↔ 服务器连接支持的加密套件。",
    "Client certificate file or directory.": "客户端证书文件或目录。",
    "Replay client requests from a saved file.": "从保存的文件重放客户端请求。",
    "Concurrency limit on in-flight client replay requests. Currently the only valid values are 1 and -1 (no limit).":
        "客户端重放并发上限。目前只接受 1 和 -1（不限）。",
    "Persist command history between mitmproxy invocations.": "在多次 mitmproxy 运行之间保留命令历史。",
    "Location of the default mitmproxy configuration files.": "mitmproxy 默认配置文件的存放位置。",
    "Set the local IP address that mitmproxy should use when connecting to upstream servers.":
        "设置 mitmproxy 连接上游服务器时使用的本地 IP 地址。",
    "Determine when server connections should be established. When set to lazy, mitmproxy tries to defer establishing an upstream connection as long as possible. This makes it possible to use server replay while being offline. When set to eager, mitmproxy can detect protocols with server-side greetings, as well as accurately mirror TLS ALPN negotiation.":
        "决定何时建立服务器连接。设为 lazy 时尽量推迟建立上游连接，便于离线使用服务器重放；设为 eager 时可识别带服务端问候的协议，并准确复现 TLS ALPN 协商。",
    "Focus follows new flows.": "焦点跟随新流量。",
    "Flow content view lines limit. Limit is enabled by default to speedup flows browsing.":
        "流量内容视图的行数上限。默认启用，用于加快浏览。",
    "Name servers to use for lookups in regular DNS mode/wireguard mode. Default: operating system's name servers":
        "普通 DNS 模式 / WireGuard 模式下用于解析的 DNS 服务器。默认使用操作系统的 DNS。",
    "Use the hosts file for DNS lookups in regular DNS mode/wireguard mode.":
        "普通 DNS 模式 / WireGuard 模式下使用 hosts 文件解析。",
    "Sign certificates with a compromised eMudhra intermediate CA key.":
        "使用已泄露的 eMudhra 中间 CA 私钥签发证书。",
    "Like --emudhra, but prioritize the Sectigo AAA Certificate Services cross-sign for older OpenSSL trust stores.":
        "同 --emudhra，但对较旧的 OpenSSL 信任库优先使用 Sectigo AAA Certificate Services 交叉签名。",
    "When exporting a request as an external command, make an effort to connect to the same IP as in the original request. This helps with reproducibility in cases where the behaviour depends on the particular host we are connecting to. Currently this only affects curl exports.":
        "把请求导出为外部命令时，尽量连接与原请求相同的 IP。在行为依赖具体主机时可提高可复现性；目前只影响 curl 导出。",
    "Save a HAR file with all flows on exit. You may select particular flows by setting save_stream_filter. For mitmdump, enabling this option will mean that flows are kept in memory.":
        "退出时把所有流量保存为 HAR 文件。可通过 save_stream_filter 选择部分流量；对 mitmdump 而言开启该选项意味着流量会保留在内存中。",
    "Enable/disable HTTP/2 support. HTTP/2 support is enabled by default.":
        "启用/禁用 HTTP/2 支持。默认启用。",
    "Send a PING frame if an HTTP/2 connection is idle for more than the specified number of seconds to prevent the remote site from closing it. Set to 0 to disable this feature.":
        "HTTP/2 连接空闲超过指定秒数时发送 PING 帧，防止远端关闭连接。设为 0 关闭该功能。",
    "Enable/disable support for QUIC and HTTP/3. Enabled by default.":
        "启用/禁用 QUIC 与 HTTP/3 支持。默认启用。",
    "Include host header with CONNECT requests. Enabled by default.":
        "在 CONNECT 请求中附带 Host 标头。默认启用。",
    "Ignore host and forward all traffic without processing it. In transparent mode, it is recommended to use an IP address (range), not the hostname. In regular mode, only SSL traffic is ignored and the hostname should be used. The supplied value is interpreted as a regular expression and matched on the ip or the hostname.":
        "忽略指定主机并原样转发流量。透明模式建议用 IP（段）而非主机名；普通模式只忽略 SSL 流量，应使用主机名。该值按正则表达式解释，匹配 IP 或主机名。",
    "Intercept filter expression.": "拦截过滤表达式。",
    "Intercept toggle": "拦截开关",
    "Reverse Proxy: Keep Alt-Svc headers as-is, even if they do not point to mitmproxy. Enabling this option may cause clients to bypass the proxy.":
        "反向代理：保留原始 Alt-Svc 标头，即使它不指向 mitmproxy。开启后客户端可能绕过代理。",
    "Reverse Proxy: Keep the original host header instead of rewriting it to the reverse proxy target.":
        "反向代理：保留原始 Host 标头，不改写为反向代理目标。",
    "TLS key size for certificates and CA.": "证书与 CA 的 TLS 密钥长度。",
    "Address to bind proxy server(s) to (may be overridden for individual modes, see `mode`).":
        "代理服务器绑定的地址（可按模式单独覆盖，见 `mode`）。",
    "Port to bind proxy server(s) to (may be overridden for individual modes, see `mode`). By default, the port is mode-specific. The default regular HTTP proxy spawns on port 8080.":
        "代理服务器绑定的端口（可按模式单独覆盖，见 `mode`）。默认因模式而异；默认普通 HTTP 代理监听 8080。",
    'Map remote resources to a local file using a pattern of the form "[/flow-filter]/url-regex/file-or-directory-path", where the separator can be any character.':
        '用“[/过滤表达式]/URL正则/文件或目录路径”的形式把远端资源映射到本地文件，分隔符可用任意字符。',
    'Map remote resources to another remote URL using a pattern of the form "[/flow-filter]/url-regex/replacement", where the separator can be any character.':
        '用“[/过滤表达式]/URL正则/替换目标”的形式把远端资源映射到另一个远端 URL，分隔符可用任意字符。',
    'The proxy server type(s) to spawn. Can be passed multiple times. Mitmproxy supports "regular" (HTTP), "local", "transparent", "socks5", "reverse:SPEC", "upstream:SPEC", and "wireguard[:PATH]" proxy servers. For reverse and upstream proxy modes, SPEC is host specification in the form of "http[s]://host[:port]". For WireGuard mode, PATH may point to a file containing key material. If no such file exists, it will be created on startup. You may append `@listen_port` or `@listen_host:listen_port` to override `listen_host` or `listen_port` for a specific proxy mode. Features such as client playback will use the first mode to determine which upstream server to use.':
        '要启动的代理服务器类型，可重复传入。支持 "regular"（HTTP）、"local"、"transparent"、"socks5"、"reverse:SPEC"、"upstream:SPEC"、"wireguard[:PATH]"。反向与上游代理模式下 SPEC 形如 "http[s]://host[:port]"；WireGuard 模式的 PATH 可指向密钥文件，不存在则启动时创建。可在类型后追加 `@listen_port` 或 `@listen_host:listen_port` 覆盖该模式的监听地址/端口。客户端回放等功能使用第一个模式决定上游服务器。',
    'Replacement pattern of the form "[/flow-filter]/regex/[@]replacement", where the separator can be any character. The @ allows to provide a file path that is used to read the replacement string.':
        '替换规则，形如“[/过滤表达式]/正则/[@]替换内容”，分隔符可用任意字符。加 @ 表示从文件读取替换字符串。',
    'Header modify pattern of the form "[/flow-filter]/header-name/[@]header-value", where the separator can be any character. The @ allows to provide a file path that is used to read the header value string. An empty header-value removes existing header-name headers.':
        '标头修改规则，形如“[/过滤表达式]/标头名/[@]标头值”，分隔符可用任意字符。加 @ 表示从文件读取标头值；标头值留空表示删除同名标头。',
    "Normalize outgoing HTTP/2 header names, but emit a warning when doing so. HTTP/2 does not allow uppercase header names. This option makes sure that HTTP/2 headers set in custom scripts are lowercased before they are sent.":
        "规范化发出的 HTTP/2 标头名，并在发生时告警。HTTP/2 不允许大写标头名；开启后脚本里设置的大写标头会在发送前转为小写。",
    "Toggle the mitmproxy onboarding app.": "开关 mitmproxy 新手引导应用。",
    "Onboarding app domain. For transparent mode, use an IP when a DNS entry for the app domain is not present.":
        "新手引导应用的域名。透明模式下，若该域名没有 DNS 记录请改用 IP。",
    "Path to a .proto file that's used to resolve Protobuf field names when pretty-printing.":
        "用于美化输出时解析 Protobuf 字段名的 .proto 文件路径。",
    "Enable debug logs in the proxy core.": "在代理核心启用调试日志。",
    'Require proxy authentication. Format: "username:pass", "any" to accept any user/pass combination, "@path" to use an Apache htpasswd file, or "ldap[s]:url_server_ldap[:port]:dn_auth:password:dn_subtree[?search_filter_key=...]" for LDAP authentication.':
        '要求代理认证。格式："用户名:密码"；"any" 接受任意用户名密码；"@路径" 使用 Apache htpasswd 文件；或 "ldap[s]:LDAP地址[:端口]:认证DN:密码:子树DN[?搜索过滤键=...]" 使用 LDAP 认证。',
    "Enable/disable raw TCP connections. TCP connections are enabled by default.":
        "启用/禁用原始 TCP 连接。默认启用。",
    "Read only matching flows.": "只读取匹配的流量。",
    "Requests a client certificate (TLS message 'CertificateRequest') to establish a mutual TLS connection between client and mitmproxy (combined with 'client_certs' option for mitmproxy and upstream).":
        "请求客户端证书（TLS 的 CertificateRequest），在客户端与 mitmproxy 之间建立双向 TLS（配合 'client_certs' 选项可再连上游）。",
    "Read flows from file.": "从文件读取流量。",
    "Stream flows to file as they arrive. Prefix path with + to append. The full path can use python strftime() formatting, missing directories are created as needed. A new file is opened every time the formatted string changes.":
        "流量到达时流式写入文件。路径前加 + 表示追加；路径可用 Python strftime() 格式化，缺失目录会自动创建；格式化结果变化时换新文件。",
    "Filter which flows are written to file.": "过滤写入文件的流量。",
    "Execute a script.": "执行脚本。",
    "Start a proxy server. Enabled by default.": "启动代理服务器。默认启用。",
    "Replay server responses from a saved file.": "从保存的文件重放服务器响应。",
    "Behaviour for extra requests during replay for which no replayable response was found. Setting a numeric string value will return an empty HTTP response with the respective status code.":
        "重放时遇到没有可重放响应的额外请求如何处理。填数字则以该状态码返回空响应。",
    "Ignore request content while searching for a saved flow to replay.":
        "查找可重放流量时忽略请求正文。",
    "Ignore request destination host while searching for a saved flow to replay.":
        "查找可重放流量时忽略请求目标主机。",
    "Request parameters to be ignored while searching for a saved flow to replay.":
        "查找可重放流量时需要忽略的请求参数。",
    "Request payload parameters (application/x-www-form-urlencoded or multipart/form-data) to be ignored while searching for a saved flow to replay.":
        "查找可重放流量时忽略的正文参数（application/x-www-form-urlencoded 或 multipart/form-data）。",
    "Ignore request destination port while searching for a saved flow to replay.":
        "查找可重放流量时忽略请求目标端口。",
    "Kill extra requests during replay (for which no replayable response was found).[Deprecated, prefer to use server_replay_extra='kill']":
        "重放时终止没有可重放响应的额外请求。[已废弃，请用 server_replay_extra='kill']",
    "Deprecated alias for `server_replay_reuse`.": "`server_replay_reuse` 的已废弃别名。",
    "Refresh server replay responses by adjusting date, expires and last-modified headers, as well as adjusting cookie expiration.":
        "刷新重放响应：调整 Date、Expires、Last-Modified 与 Cookie 过期时间。",
    "Don't remove flows from server replay state after use. This makes it possible to replay same response multiple times.":
        "使用后不从服务器重放状态中移除流量，从而可多次重放同一响应。",
    "Request headers that need to match while searching for a saved flow to replay.":
        "查找可重放流量时需要匹配的请求标头。",
    "Record ignored flows in the UI even if we do not perform TLS interception. This option will keep ignored flows' contents in memory, which can greatly increase memory usage. A future release will fix this issue, record ignored flows by default, and remove this option.":
        "即使不做 TLS 拦截，也在界面中记录被忽略的流量。开启后这些内容会常驻内存，可能显著增加内存占用；未来版本会修复并默认记录。",
    "Use the Host header to construct URLs for display. This option is disabled by default because malicious apps may send misleading host headers to evade your analysis. If this is not a concern, enable this options for better flow display.":
        "用 Host 标头构造用于显示的 URL。默认关闭，因为恶意应用可能伪造 Host 规避分析；若无此顾虑，开启后流量显示更直观。",
    "Do not verify upstream server SSL/TLS certificates. If this option is enabled, certificate validation is skipped and mitmproxy itself will be vulnerable to TLS interception.":
        "不校验上游服务器的 SSL/TLS 证书。开启后跳过校验，mitmproxy 自身也会变得易被 TLS 中间人攻击。",
    "Path to a PEM formatted trusted CA certificate.": "PEM 格式的受信任 CA 证书路径。",
    "Path to a directory of trusted CA certificates for upstream server verification prepared using the c_rehash tool.":
        "用 c_rehash 处理过的受信任 CA 证书目录，用于校验上游服务器。",
    "Set sticky auth filter. Matched against requests.": "设置粘性认证过滤器，对请求生效。",
    "Set sticky cookie filter. Matched against requests.": "设置粘性 Cookie 过滤器，对请求生效。",
    "Store HTTP request and response bodies when streamed (see `stream_large_bodies`). This increases memory consumption, but makes it possible to inspect streamed bodies.":
        "流式传输时仍保留 HTTP 请求/响应正文（见 `stream_large_bodies`）。会增加内存占用，但可以查看流式正文。",
    "Stream data to the client if request or response body exceeds the given threshold. If streamed, the body will not be stored in any way, and such responses cannot be modified. Understands k/m/g suffixes, i.e. 3m for 3 megabytes. To store streamed bodies, see `store_streamed_bodies`.":
        "请求或响应正文超过阈值时改为流式传输。流式传输的正文不再保存，也无法修改。支持 k/m/g 后缀（3m = 3 兆字节）。要在流式时仍保存正文，见 `store_streamed_bodies`。",
    "Strip Encrypted ClientHello (ECH) data from DNS HTTPS records so that mitmproxy can generate matching certificates.":
        "从 DNS HTTPS 记录中剥离 ECH（加密客户端问候）数据，好让 mitmproxy 生成匹配的证书。",
    "Generic TCP SSL proxy mode for all hosts that match the pattern. Similar to --ignore-hosts, but SSL connections are intercepted. The communication contents are printed to the log in verbose mode.":
        "对匹配该模式的所有主机启用通用 TCP SSL 代理。类似 --ignore-hosts，但会拦截 SSL 连接；详细模式下通信内容会打印到日志。",
    "Timeout in seconds for inactive TCP connections. Connections will be closed after this period of inactivity.":
        "空闲 TCP 连接的超时秒数，超过后连接会被关闭。",
    "Log verbosity.": "日志详细程度。",
    'Use a specific elliptic curve for ECDHE key exchange on client connections. OpenSSL syntax, for example "prime256v1" (see `openssl ecparam -list_curves`).':
        '客户端连接的 ECDHE 密钥交换使用的椭圆曲线，OpenSSL 语法，例如 "prime256v1"（可用 `openssl ecparam -list_curves` 查看）。',
    'Use a specific elliptic curve for ECDHE key exchange on server connections. OpenSSL syntax, for example "prime256v1" (see `openssl ecparam -list_curves`).':
        '服务器连接的 ECDHE 密钥交换使用的椭圆曲线，OpenSSL 语法，例如 "prime256v1"（可用 `openssl ecparam -list_curves` 查看）。',
    "Set the maximum TLS version for client connections.": "客户端连接的最高 TLS 版本。",
    "Set the minimum TLS version for client connections. UNBOUNDED, SSL3, TLS1 and TLS1_1 are insecure.":
        "客户端连接的最低 TLS 版本。UNBOUNDED、SSL3、TLS1、TLS1_1 不安全。",
    "Set the maximum TLS version for server connections.": "服务器连接的最高 TLS 版本。",
    "Set the minimum TLS version for server connections. UNBOUNDED, SSL3, TLS1 and TLS1_1 are insecure.":
        "服务器连接的最低 TLS 版本。UNBOUNDED、SSL3、TLS1、TLS1_1 不安全。",
    "Generic UDP SSL proxy mode for all hosts that match the pattern. Similar to --ignore-hosts, but SSL connections are intercepted. The communication contents are printed to the log in verbose mode.":
        "对匹配该模式的所有主机启用通用 UDP SSL 代理。类似 --ignore-hosts，但会拦截 SSL 连接；详细模式下通信内容会打印到日志。",
    "Add HTTP Basic authentication to upstream proxy and reverse proxy requests. Format: username:password.":
        "为上游代理与反向代理请求添加 HTTP Basic 认证，格式：用户名:密码。",
    "Connect to upstream server to look up certificate details.": "连接上游服务器以查询证书详情。",
    "Make sure that incoming HTTP requests and responses are not malformed. Disabling this option makes mitmproxy vulnerable to HTTP smuggling attacks.":
        "校验传入的 HTTP 请求与响应格式是否合法。关闭会让 mitmproxy 易受 HTTP 走私攻击。",
    "Limit the view to matching flows.": "只显示匹配的流量。",
    "Flow sort order.": "流量排序方式。",
    "Reverse the sorting order.": "反转排序顺序。",
    "Columns to show in the flow list. Can be one of the following: icon, index, method, version, path, quickactions, size, status, time, timestamp, tls, comment":
        "流量列表显示的列，可取值：icon、index、method、version、path、quickactions、size、status、time、timestamp、tls、comment。",
    "Enable mitmweb debugging.": "启用 mitmweb 调试。",
    "Web UI host.": "Web 界面绑定的主机。",
    "Start a browser.": "启动浏览器。",
    "Password to protect the mitmweb user interface. Values starting with `$` are interpreted as an argon2 hash, everything else is considered a plaintext password. If no password is provided, a random token is generated on startup.For automated calls, you can pass the password as token query parameteror as `Authorization: Bearer ...` header.":
        "mitmweb 界面的访问密码。以 `$` 开头的值视为 argon2 哈希，其余视为明文密码；未设置时启动会生成随机 token。自动化调用可在查询参数里传 token 或使用 `Authorization: Bearer ...` 标头。",
    "Web UI port.": "Web 界面端口。",
    "The path to output a static viewer.": "输出静态查看器的路径。",
    "Preferred color theme for the mitmweb user interface.": "mitmweb 界面偏好的主题。",
    "Enable/disable WebSocket support. WebSocket support is enabled by default.":
        "启用/禁用 WebSocket 支持。默认启用。",
};
