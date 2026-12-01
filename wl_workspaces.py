"""Minimal pure-Python Wayland client for ext-workspace-v1 (list + activate workspaces).

No third-party dependencies: speaks the Wayland wire protocol directly.
"""
import os, socket, struct, time

_ID_FIELD = 1  # object ids we allocate start here


class _Wl:
    def __init__(self):
        path = os.environ.get("WAYLAND_DISPLAY", "wayland-0")
        if not os.path.isabs(path):
            path = os.path.join(os.environ["XDG_RUNTIME_DIR"], path)
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.s.connect(path)
        self.next_id = 2
        self.buf = b""
        self.kind = {1: "display"}

    def new_id(self, kind):
        i = self.next_id; self.next_id += 1; self.kind[i] = kind; return i

    def send(self, obj, opcode, payload=b""):
        self.s.sendall(struct.pack("=II", obj, ((8 + len(payload)) << 16) | opcode) + payload)

    @staticmethod
    def s_(text):
        b = text.encode() + b"\0"
        return struct.pack("=I", len(b)) + b + b"\0" * (-len(b) % 4)

    def events(self, timeout=2.0):
        """Yield (obj, opcode, payload) until the caller stops iterating."""
        end = time.time() + timeout
        while True:
            while len(self.buf) >= 8:
                obj, w = struct.unpack_from("=II", self.buf)
                size = w >> 16
                if len(self.buf) < size: break
                payload = self.buf[8:size]; self.buf = self.buf[size:]
                yield obj, w & 0xFFFF, payload
            left = end - time.time()
            if left <= 0: raise TimeoutError("compositor did not answer")
            self.s.settimeout(left)
            data = self.s.recv(65536)
            if not data: raise ConnectionError("compositor closed connection")
            self.buf += data

    @staticmethod
    def rd_str(p, off):
        n = struct.unpack_from("=I", p, off)[0]
        t = p[off + 4: off + 4 + n - 1].decode(errors="replace") if n else ""
        return t, off + 4 + ((n + 3) & ~3)


def _roundtrip(wl):
    cb = wl.new_id("callback")
    wl.send(1, 0, struct.pack("=I", cb))  # wl_display.sync
    return cb


def snapshot(wl=None):
    """Return (wl, manager_id, outputs, workspaces, groups)."""
    wl = wl or _Wl()
    reg = wl.new_id("registry")
    wl.send(1, 1, struct.pack("=I", reg))  # get_registry
    cb = _roundtrip(wl)
    globs = []
    for obj, op, p in wl.events():
        if obj == reg and op == 0:
            name = struct.unpack_from("=I", p)[0]
            iface, off = wl.rd_str(p, 4)
            globs.append((name, iface, struct.unpack_from("=I", p, off)[0]))
        elif obj == cb: break
    mgr_g = next((g for g in globs if g[1] == "ext_workspace_manager_v1"), None)
    if not mgr_g: raise RuntimeError("compositor has no ext-workspace support")

    def bind(g, ver):
        i = wl.new_id(g[1])
        wl.send(reg, 0, struct.pack("=I", g[0]) + wl.s_(g[1]) + struct.pack("=II", ver, i))
        return i

    outputs = {}  # object id -> name
    for g in globs:
        if g[1] == "wl_output": outputs[bind(g, min(g[2], 4))] = ""
    mgr = bind(mgr_g, 1)
    cb = _roundtrip(wl)
    groups, ws = {}, {}
    for obj, op, p in wl.events():
        k = wl.kind.get(obj)
        if obj == cb: break  # everything sent before our sync has arrived
        if k == "wl_output" and op == 4: outputs[obj] = wl.rd_str(p, 0)[0]
        elif obj == mgr and op == 0:
            gid = struct.unpack_from("=I", p)[0]; wl.kind[gid] = "group"; groups[gid] = {"outputs": [], "ws": []}
        elif obj == mgr and op == 1:
            wid = struct.unpack_from("=I", p)[0]; wl.kind[wid] = "ws"
            ws[wid] = {"name": "", "id": "", "active": False, "coords": []}
        elif k == "group" and op == 1: groups[obj]["outputs"].append(struct.unpack_from("=I", p)[0])
        elif k == "group" and op == 3: groups[obj]["ws"].append(struct.unpack_from("=I", p)[0])
        elif k == "ws" and obj in ws:
            if op == 0: ws[obj]["id"] = wl.rd_str(p, 0)[0]
            elif op == 1: ws[obj]["name"] = wl.rd_str(p, 0)[0]
            elif op == 2:
                n = struct.unpack_from("=I", p)[0]
                ws[obj]["coords"] = list(struct.unpack_from(f"={n // 4}I", p, 4))
            elif op == 3: ws[obj]["active"] = bool(struct.unpack_from("=I", p)[0] & 1)
    return wl, mgr, outputs, ws, groups


def list_workspaces():
    """[{'output': 'DP-3', 'workspaces': [{'name','active','handle'}...]}, ...]"""
    wl, mgr, outputs, ws, groups = snapshot()
    res = []
    for gid, g in groups.items():
        out = ", ".join(outputs.get(o, "") or "?" for o in g["outputs"]) or "All displays"
        items = [dict(ws[w], handle=w) for w in g["ws"] if w in ws]
        items.sort(key=lambda x: (x["coords"] or [0], x["name"]))
        res.append({"output": out, "workspaces": items})
    wl.s.close()
    return res


def activate(output, name):
    """Switch `output`'s group to workspace `name`."""
    wl, mgr, outputs, ws, groups = snapshot()
    for g in groups.values():
        out = ", ".join(outputs.get(o, "") or "?" for o in g["outputs"]) or "All displays"
        if out != output: continue
        for w in g["ws"]:
            if ws.get(w, {}).get("name") == name:
                wl.send(w, 1)           # ext_workspace_handle_v1.activate
                wl.send(mgr, 0)         # manager.commit
                cb = _roundtrip(wl)
                for obj, op, _p in wl.events():
                    if obj == cb: break
                wl.s.close()
                return f"Workspace {name}"
    wl.s.close()
    raise RuntimeError(f"workspace {name} not found on {output}")


if __name__ == "__main__":
    for g in list_workspaces():
        print(g["output"], [(w["name"], "*" if w["active"] else "") for w in g["workspaces"]])
