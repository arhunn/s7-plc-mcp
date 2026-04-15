# S7 PLC MCP Server

Siemens S7-1200/1500 PLC 通讯 MCP 服务，通过 TCP 102 端口直连 PLC，使用 `python-snap7` 纯 Python 实现（无需外部 DLL）。

## 系统要求

- **Python 3.11+**（推荐 3.13+）
- **Windows / Linux / macOS**（纯 Python，无平台依赖）
- 网络可达 PLC（TCP 端口 102）

## 安装

### Windows

```powershell
# 1. 安装依赖
pip install -r requirements.txt

# 2. 注册到 mcporter（编辑 mcporter.json，添加以下条目）
#    见下方 "配置" 部分
```

### Linux / macOS

```bash
# 1. 安装依赖
pip3 install -r requirements.txt

# 2. 注册到 mcporter
#    见下方 "配置" 部分
```

## 配置

在 `mcporter.json` 中添加：

```json
{
  "s7-plc": {
    "command": "python",
    "args": ["<路径>\\s7_mcp_server.py"],
    "env": {
      "PLC_IP": "192.168.1.188",
      "PLC_RACK": "0",
      "PLC_SLOT": "1"
    }
  }
}
```

> **Linux/macOS**: `command` 改为 `"python3"`，`args` 路径使用 `/` 分隔符。

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `PLC_IP` | `192.168.1.188` | PLC IP 地址 |
| `PLC_RACK` | `0` | PLC 机架号 |
| `PLC_SLOT` | `1` | PLC 插槽号（1200/1500 通常为 1） |

## PLC 侧要求

1. **TIA Portal 设置**：CPU 属性 → 防护与安全 → 连接机制 → 勾选 **"允许来自远程对象的 PUT/GET 通信访问"**
2. PLC 的 TCP 102 端口必须可达（防火墙放行）
3. S7-1200/1500 固件版本不限

## 可用工具

| 工具 | 说明 |
|------|------|
| `connect` | 连接到 PLC |
| `disconnect` | 断开连接 |
| `plc_status` | 获取 PLC 状态和 CPU 信息 |
| `read_bool` / `write_bool` | 读写 BOOL |
| `read_int` / `write_int` | 读写 INT（16位有符号） |
| `read_dint` / `write_dint` | 读写 DINT（32位有符号） |
| `read_real` / `write_real` | 读写 REAL（32位浮点） |
| `read_word` / `write_word` | 读写 WORD（16位无符号） |
| `read_dword` / `write_dword` | 读写 DWORD（32位无符号） |
| `read_sint` / `write_sint` | 读写 SINT（8位有符号） |
| `read_usint` / `write_usint` | 读写 USINT（8位无符号） |
| `read_uint` / `write_uint` | 读写 UINT（16位无符号） |
| `read_udint` / `write_udint` | 读写 UDINT（32位无符号） |
| `read_string` / `write_string` | 读写 STRING |
| `db_read` / `db_write` | 原始字节读写 |
| `read_area` | 读取任意 PLC 存储区（I/Q/M/DB/C/T） |
| `read_inputs` / `read_outputs` / `read_memory` | 快捷读取 I/Q/M 区 |
| `write_memory` | 写入 M 区 |

## 调用示例

```bash
# 检查 PLC 状态
mcporter call s7-plc.plc_status

# 读取 DB1.DBD4（REAL 浮点）
mcporter call s7-plc.read_real db_number=1 start=4

# 读取 DB1.DBX12.1（BOOL）
mcporter call s7-plc.read_bool db_number=1 byte_offset=12 bit=1

# 写入 REAL 值
mcporter call s7-plc.write_real db_number=1 start=4 value=42.5
```

## ⚠️ 写操作警告

所有 `write_*` 工具会直接修改 PLC 寄存器数据。**写入前请确认：**
- 你了解目标地址的含义
- 写入值在安全范围内
- 不会影响正在运行的工艺过程

## 许可

基于 `python-snap7`（LGPL）和 `mcp`（MIT）。
