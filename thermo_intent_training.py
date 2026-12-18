"""Minimal compatible NodeLock (device substitute, SIMULATED data).

Created because thermo_frontend_emulator.py imports it and no copy was supplied.
Fencing tokens increase monotonically per node; only the latest token verifies,
so a stale holder is fenced out. In-memory only, no network, no persistence.
external_actions_enabled=false.
"""
external_actions_enabled = False

class NodeLock:
    def __init__(self):
        self._holder = {}   # node -> owner
        self._token = {}    # node -> latest fencing token (int)

    def acquire(self, node, owner):
        tok = self._token.get(node, 0) + 1
        self._token[node] = tok
        self._holder[node] = owner
        return tok

    def verify(self, node, token):
        return token is not None and self._token.get(node) == token

    def release(self, node, token):
        if not self.verify(node, token): return False
        # Bump token so the released token can never verify again.
        self._token[node] += 1
        self._holder.pop(node, None)
        return True

    def holder(self, node):
        return self._holder.get(node)
