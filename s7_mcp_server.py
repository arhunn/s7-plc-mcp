# -*- coding: utf-8 -*-
"""
S7 MCP Server - Siemens S7-1200/1500 PLC Communication
Version: 1.0.0

Uses python-snap7 (pure Python S7 protocol) for TCP port 102.
No Web API needed - direct native S7 protocol.

Requirements: python-snap7>=3.0.0, mcp>=1.27.0
Env: PLC_IP (default: 192.168.1.188), PLC_RACK (default: 0), PLC_SLOT (default: 1)
"""

import os, asyncio, logging, sys
from typing import Optional

# --- Dependency version check ---
try:
    import snap7
except ImportError:
    print("ERROR: python-snap7 not installed. Run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

try:
    from mcp.server import FastMCP
except ImportError:
    print("ERROR: mcp SDK not installed. Run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

from snap7.util import (
    get_bool, get_int, get_dint, get_real, get_word, get_dword,
    set_bool, set_int, set_dint, set_real, set_word, set_dword,
    get_string, set_string, get_sint, set_usint, get_uint, get_udint,
    set_sint, set_usint, set_uint, set_udint,
)
from snap7 import Area

PLC_IP = os.getenv("PLC_IP", "192.168.1.188")
PLC_RACK = int(os.getenv("PLC_RACK", "0"))
PLC_SLOT = int(os.getenv("PLC_SLOT", "1"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("s7-mcp")

plc_client: Optional[snap7.client.Client] = None

def get_client() -> snap7.client.Client:
    global plc_client
    if plc_client is None:
        plc_client = snap7.client.Client()
    return plc_client

def ensure_connected():
    c = get_client()
    if not c.get_connected():
        c.connect(PLC_IP, PLC_RACK, PLC_SLOT)
        logger.info(f"Connected to {PLC_IP} (rack={PLC_RACK}, slot={PLC_SLOT})")
    return c

mcp = FastMCP("s7-plc")

@mcp.tool()
def connect(ip: str = "", rack: int = -1, slot: int = -1) -> str:
    """Connect to a Siemens S7-1200/1500 PLC via S7 TCP protocol (port 102)."""
    global plc_client
    try:
        if plc_client:
            try: plc_client.disconnect()
            except: pass
        plc_client = snap7.client.Client()
        target_ip = ip or PLC_IP
        target_rack = rack if rack >= 0 else PLC_RACK
        target_slot = slot if slot >= 0 else PLC_SLOT
        plc_client.connect(target_ip, target_rack, target_slot)
        cpu = plc_client.get_cpu_info()
        return (
            f"Connected to {target_ip} (rack={target_rack}, slot={target_slot})\n"
            f"  Module: {cpu.ModuleTypeName.decode().strip()}\n"
            f"  Serial: {cpu.SerialNumber.decode().strip()}\n"
            f"  AS Name: {cpu.ASName.decode().strip()}"
        )
    except Exception as e:
        return f"ERROR: Connection failed: {e}"

@mcp.tool()
def disconnect() -> str:
    """Disconnect from the PLC."""
    global plc_client
    if plc_client:
        try: plc_client.disconnect()
        except: pass
    return "Disconnected"

@mcp.tool()
def plc_status() -> str:
    """Get PLC connection status, CPU info, and run/stop state. Auto-connects if needed."""
    try:
        c = ensure_connected()
        cpu = c.get_cpu_info()
        state = c.get_cpu_state()
        state_str = str(state)
        if "Run" in state_str: state_str = "Run"
        elif "Stop" in state_str: state_str = "Stop"
        mod = cpu.ModuleTypeName.decode().strip()
        ser = cpu.SerialNumber.decode().strip()
        name = cpu.ASName.decode().strip()
        lines = [f"Status: Connected to {PLC_IP}", f"  State: {state_str}"]
        if mod: lines.append(f"  Module: {mod}")
        if ser: lines.append(f"  Serial: {ser}")
        if name: lines.append(f"  Name: {name}")
        return "\n".join(lines)
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_bool(db_number: int, byte_offset: int, bit: int) -> str:
    """Read a BOOL from DB. bit: 0-7."""
    try:
        c = ensure_connected()
        if not (0 <= bit <= 7): return "ERROR: bit must be 0-7"
        data = c.db_read(db_number, byte_offset, 1)
        v = get_bool(data, 0, bit)
        return f"DB{db_number}.DBX{byte_offset}.{bit} = {'TRUE' if v else 'FALSE'}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_bool(db_number: int, byte_offset: int, bit: int, value: bool) -> str:
    """Write a BOOL to DB. value: true or false."""
    try:
        c = ensure_connected()
        if not (0 <= bit <= 7): return "ERROR: bit must be 0-7"
        data = bytearray(c.db_read(db_number, byte_offset, 1))
        set_bool(data, 0, bit, value)
        c.db_write(db_number, byte_offset, data)
        return f"OK: DB{db_number}.DBX{byte_offset}.{bit} = {'TRUE' if value else 'FALSE'}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_int(db_number: int, start: int) -> str:
    """Read a INT (signed 16-bit, -32768 to 32767) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 2)
        return f"DB{db_number}.DBW{start} (INT) = {get_int(data, 0)}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_int(db_number: int, start: int, value: int) -> str:
    """Write a INT (signed 16-bit) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(2); set_int(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBW{start} (INT) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_dint(db_number: int, start: int) -> str:
    """Read a DINT (signed 32-bit) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 4)
        return f"DB{db_number}.DBD{start} (DINT) = {get_dint(data, 0)}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_dint(db_number: int, start: int, value: int) -> str:
    """Write a DINT (signed 32-bit) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(4); set_dint(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBD{start} (DINT) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_real(db_number: int, start: int) -> str:
    """Read a REAL (IEEE 754 32-bit float) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 4)
        return f"DB{db_number}.DBD{start} (REAL) = {get_real(data, 0)}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_real(db_number: int, start: int, value: float) -> str:
    """Write a REAL (IEEE 754 32-bit float) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(4); set_real(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBD{start} (REAL) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_word(db_number: int, start: int) -> str:
    """Read a WORD (unsigned 16-bit, 0 to 65535) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 2)
        v = get_word(data, 0)
        return f"DB{db_number}.DBW{start} (WORD) = {v} (0x{v:04X})"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_word(db_number: int, start: int, value: int) -> str:
    """Write a WORD (unsigned 16-bit) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(2); set_word(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBW{start} (WORD) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_dword(db_number: int, start: int) -> str:
    """Read a DWORD (unsigned 32-bit) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 4)
        v = get_dword(data, 0)
        return f"DB{db_number}.DBD{start} (DWORD) = {v} (0x{v:08X})"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_dword(db_number: int, start: int, value: int) -> str:
    """Write a DWORD (unsigned 32-bit) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(4); set_dword(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBD{start} (DWORD) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_sint(db_number: int, start: int) -> str:
    """Read a SINT (signed 8-bit, -128 to 127) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 1)
        return f"DB{db_number}.DBB{start} (SINT) = {get_sint(data, 0)}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_sint(db_number: int, start: int, value: int) -> str:
    """Write a SINT (signed 8-bit) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(1); set_sint(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBB{start} (SINT) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_usint(db_number: int, start: int) -> str:
    """Read a USINT (unsigned 8-bit, 0 to 255) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 1)
        return f"DB{db_number}.DBB{start} (USINT) = {get_usint(data, 0)}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_usint(db_number: int, start: int, value: int) -> str:
    """Write a USINT (unsigned 8-bit) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(1); set_usint(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBB{start} (USINT) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_uint(db_number: int, start: int) -> str:
    """Read a UINT (unsigned 16-bit, 0 to 65535) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 2)
        return f"DB{db_number}.DBW{start} (UINT) = {get_uint(data, 0)}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_uint(db_number: int, start: int, value: int) -> str:
    """Write a UINT (unsigned 16-bit) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(2); set_uint(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBW{start} (UINT) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_udint(db_number: int, start: int) -> str:
    """Read a UDINT (unsigned 32-bit) from DB."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, 4)
        return f"DB{db_number}.DBD{start} (UDINT) = {get_udint(data, 0)}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_udint(db_number: int, start: int, value: int) -> str:
    """Write a UDINT (unsigned 32-bit) to DB."""
    try:
        c = ensure_connected()
        data = bytearray(4); set_udint(data, 0, value)
        c.db_write(db_number, start, data)
        return f"OK: DB{db_number}.DBD{start} (UDINT) = {value}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_string(db_number: int, start: int, max_len: int = 254) -> str:
    """Read a STRING from DB. start = header offset (2-byte header: maxLen + actualLen)."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, max_len + 2)
        return f'DB{db_number}.DBD{start} (STRING) = "{get_string(data, 0)}"'
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_string(db_number: int, start: int, value: str, max_len: int = 254) -> str:
    """Write a STRING to DB."""
    try:
        c = ensure_connected()
        data = bytearray(max_len + 2); set_string(data, 0, value, max_len)
        c.db_write(db_number, start, data)
        return f'OK: DB{db_number}.DBD{start} (STRING) = "{value}"'
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def db_read(db_number: int, start: int, size: int) -> str:
    """Read raw bytes from a DB. Returns hex dump and byte array."""
    try:
        c = ensure_connected()
        data = c.db_read(db_number, start, min(size, 200))
        return (
            f"DB{db_number}[{start}..{start+len(data)-1}] ({len(data)} bytes)\n"
            f"  HEX: {data.hex().upper()}\n"
            f"  Bytes: [{', '.join(str(b) for b in data)}]"
        )
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def db_write(db_number: int, start: int, hex_data: str) -> str:
    """Write raw bytes to a DB. hex_data: hex string like 'FF00AABB'."""
    try:
        c = ensure_connected()
        data = bytes.fromhex(hex_data.replace(" ", ""))
        c.db_write(db_number, start, data)
        return f"OK: Wrote {len(data)} bytes to DB{db_number} offset {start}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_area(area: str, start: int, size: int, db_number: int = 0) -> str:
    """Read raw bytes from any PLC memory area.
    area: PE=Inputs(I), PA=Outputs(Q), MK=Memory(M), DB=DataBlock, CT=Counters, TM=Timers
    """
    try:
        c = ensure_connected()
        am = {
            "PE": (Area.PE, "I"), "PA": (Area.PA, "Q"),
            "MK": (Area.MK, "M"), "DB": (Area.DB, "DB"),
            "CT": (Area.CT, "C"), "TM": (Area.TM, "T"),
        }
        if area not in am: return f"ERROR: Invalid area. Use: PE, PA, MK, DB, CT, TM"
        code, label = am[area]
        data = c.read_area(code, db_number, start, min(size, 200))
        sfx = f" DB{db_number}" if area == "DB" else ""
        return (
            f"{label}{sfx}[{start}..{start+len(data)-1}] ({len(data)} bytes)\n"
            f"  HEX: {data.hex().upper()}\n"
            f"  Bytes: [{', '.join(str(b) for b in data)}]"
        )
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_inputs(size: int = 16) -> str:
    """Read PLC physical inputs (I area)."""
    try:
        c = ensure_connected()
        data = c.read_area(Area.PE, 0, 0, min(size, 128))
        return f"Inputs I0..I{size-1} ({size} bytes)\n  HEX: {data.hex().upper()}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_outputs(size: int = 16) -> str:
    """Read PLC physical outputs (Q area)."""
    try:
        c = ensure_connected()
        data = c.read_area(Area.PA, 0, 0, min(size, 128))
        return f"Outputs Q0..Q{size-1} ({size} bytes)\n  HEX: {data.hex().upper()}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def read_memory(size: int = 16) -> str:
    """Read PLC memory/merkers (M area)."""
    try:
        c = ensure_connected()
        data = c.read_area(Area.MK, 0, 0, min(size, 128))
        return f"Memory M0..M{size-1} ({size} bytes)\n  HEX: {data.hex().upper()}"
    except Exception as e:
        return f"ERROR: {e}"

@mcp.tool()
def write_memory(start: int, hex_data: str) -> str:
    """Write to PLC memory/merkers (M area)."""
    try:
        c = ensure_connected()
        data = bytes.fromhex(hex_data.replace(" ", ""))
        c.write_area(Area.MK, 0, start, data)
        return f"OK: Wrote {len(data)} bytes to M{start}"
    except Exception as e:
        return f"ERROR: {e}"

if __name__ == "__main__":
    logger.info(f"S7 MCP Server starting (PLC: {PLC_IP}, rack={PLC_RACK}, slot={PLC_SLOT})")
    mcp.run(transport="stdio")
