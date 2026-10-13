import re
try:
    cfg = json.loads(code)
    bad = None
except ValueError as e:
    cfg, bad = {}, e
C.ok("The file is valid JSON", bad is None,
     f"JSON error: {bad}. A missing comma or an extra one at the end is the usual cause.")
servers = cfg.get("mcpServers", {}) if isinstance(cfg, dict) else {}
C.ok("It has an mcpServers block with your server in it", isinstance(servers, dict) and servers,
     "The top level must be {\"mcpServers\": {\"campus\": {...}}}.")
ABS = re.compile(r"^(/|[A-Za-z]:\\)")
for name, s in (servers.items() if isinstance(servers, dict) else []):
    cmd = s.get("command", "")
    args = s.get("args", [])
    C.ok(f"'{name}': command is a full path to a Python", bool(ABS.match(cmd)) and "python" in cmd.lower(),
         f"command is {cmd!r}. Claude Desktop doesn't start in your project folder, so use the full path to the venv's python.")
    C.ok(f"'{name}': the Python is the one inside your venv", "venv" in cmd.lower() or "env" in cmd.lower(),
         "Point to .venv/bin/python (macOS) or .venv\\Scripts\\python.exe (Windows), where mcp is installed.")
    C.ok(f"'{name}': args holds the full path to your server file",
         bool(args) and bool(ABS.match(args[0])) and args[0].endswith(".py"),
         f"args is {args!r}. Give the full path ending in .py.")
    C.ok(f"'{name}': Windows backslashes are doubled", "\\" not in code.replace("\\\\", ""),
         "In JSON every backslash must be written twice: C:\\\\Users\\\\you\\\\…")
