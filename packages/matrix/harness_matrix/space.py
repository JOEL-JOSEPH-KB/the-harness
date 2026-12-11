"""An allowlisted Matrix text channel over ASP."""

import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path

from agent_space.space import Refused, Space, Uncertain
from agent_space.util import now

from .transport import Client, MatrixError

TEXT = {"type": "object", "properties": {"text": {"type": "string", "minLength": 1, "maxLength": 4000}},
        "required": ["text"], "additionalProperties": False}
VOCABULARY = {
    "namespaces": {"matrix": {"version": "0.1.0", "line": "A Matrix bot account"}},
    "types": {
        "matrix.account": {"line": "Connection status."},
        "matrix.chat": {"line": "An allowed Matrix room."},
        "matrix.message": {"line": "A text message in an allowed room."},
    },
    "verbs": {
        "matrix.send": {"line": "Send text to a room.", "object": "matrix.chat", "params": TEXT,
                        "effect": "send", "default": {"end": "refused"}, "stale": "allow"},
        "matrix.reply": {"line": "Reply in the same room.", "object": "matrix.message", "params": TEXT,
                         "effect": "change", "default": {"end": "refused"}, "stale": "allow"},
    },
    "events": {
        "matrix.connection_failed": {"line": "Matrix sync failed.", "perceived": "all"},
        "matrix.online": {"line": "Connection status changed.", "perceived": "all"},
        "matrix.message": {"line": "A room message arrived.", "perceived": "all"},
        "matrix.sent": {"line": "A message was sent.", "perceived": "all"},
    },
}


class MatrixSpace:
    def __init__(self, client, user, rooms, cursor, owner=None):
        self.client = client
        self.user = user
        self.rooms = rooms
        self.cursor = cursor
        self.owner = owner
        state = json.loads(cursor.read_text()) if cursor.exists() else {}
        self.since = state.get("since")
        self.encrypted = set(state.get("encrypted", []))
        self.messages = {}
        self.online = False
        self.space = Space(capabilities={
            "state": "external", "lifetime": "lasting", "forms": ["text"],
            "participants": {"default_role": "member", "outside": True, "roles": {
                "owner": {"line": "Account owner.", "verbs": ["*"], "consent": True},
                "member": {"line": "Send and reply.", "verbs": ["matrix.send", "matrix.reply"]},
                "guest": {"line": "Read only.", "verbs": []},
            }},
        }, vocabulary=VOCABULARY)
        self.space.handlers.admit = self.admit
        self.space.handlers.observe = self.observe
        self.space.handlers.verbs.update({"matrix.send": self.deliver, "matrix.reply": self.deliver})

    def admit(self, request):
        if request["role"] == "owner" and (not self.owner or request.get("participant") != self.owner):
            raise Refused("forbidden", "Only the configured identity may take the owner role")
        return request["role"]

    def observe(self, ctx):
        things = [{"id": "account", "type": "matrix.account", "online": self.online, "user": self.user}]
        things.extend({"id": "group:" + r, "type": "matrix.chat", "kind": "group", "group": r,
                       "mode": "mention"} for r in sorted(self.rooms))
        out = {"structure": {"things": [*things, *self.messages.values()]}, "confirmed": now()}
        if "text" in ctx.forms:
            lines = [f"[{m['chat']}] {m['from']}: {m['text']}" for m in self.messages.values()]
            out["forms"] = {"text": {"media": "text/plain", "data": "\n".join(lines) or "(no messages)"}}
        return out

    def receive(self, room, event):
        if not isinstance(event, dict) or not isinstance(event.get("content"), dict):
            return
        sender, eid = event.get("sender"), event.get("event_id")
        content = event.get("content") or {}
        if (not isinstance(sender, str) or not isinstance(eid, str) or room not in self.rooms or not sender or sender == self.user or not eid
                or event.get("type") != "m.room.message" or content.get("msgtype") != "m.text"
                or not isinstance(content.get("body"), str) or not content["body"]):
            return
        mid, chat = "msg:" + eid, "group:" + room
        if mid in self.messages:
            return
        mentions = content.get("m.mentions")
        users = mentions.get("user_ids") if isinstance(mentions, dict) else None
        named = isinstance(users, list) and self.user in users
        record = {"chat": chat, "from": "matrix:" + sender, "name": sender,
                  "text": content["body"], "time": now()}
        self.space.emit("matrix.message", {**record, "message": mid, "named": named,
                        "addressed": named, "owner": False}, things=[mid, chat], source="outside")
        self.messages[mid] = {"id": mid, "type": "matrix.message", **record}
        if len(self.messages) > 300:
            del self.messages[next(iter(self.messages))]

    async def poll_once(self):
        page = await self.client.sync(self.since, self.rooms)
        token = page.get("next_batch")
        if not isinstance(token, str) or not token:
            raise MatrixError("Missing sync cursor")
        for room, data in page.get("rooms", {}).get("join", {}).items():
            if room not in self.rooms:
                continue
            events = data.get("timeline", {}).get("events", [])
            state = data.get("state", {}).get("events", [])
            if any(isinstance(e, dict) and e.get("type") == "m.room.encryption" for e in [*state, *events]):
                self.encrypted.add(room)
            if self.since is not None and room not in self.encrypted:
                for event in events:
                    self.receive(room, event)
        if token != self.since:
            temp = self.cursor.with_suffix(".tmp")
            temp.write_text(json.dumps({"since": token, "encrypted": sorted(self.encrypted)}))
            temp.replace(self.cursor)
            self.since = token

    async def deliver(self, ctx):
        chat, reply = ctx.object, None
        if ctx.verb == "matrix.reply":
            if ctx.object not in self.messages:
                raise Refused("matrix.unknown_message", "Unknown Matrix message")
            chat = self.messages[ctx.object]["chat"]
            reply = ctx.object.removeprefix("msg:")
        if not chat or not chat.startswith("group:") or chat[6:] not in self.rooms:
            raise Refused("matrix.unknown_chat", "Room is not allowed")
        if chat[6:] in self.encrypted or not self.online:
            raise Refused("matrix.unavailable", "Encrypted room or account offline")
        txn = hashlib.sha256(ctx.id.encode()).hexdigest()
        try:
            eid = await self.client.send(chat[6:], ctx.args["text"], txn, reply)
        except MatrixError as error:
            raise Uncertain("matrix.delivery_unknown", str(error), unconfirmed=["delivery"]) from None
        receipt = {"chat": chat, "message_id": eid}
        ctx.emit("matrix.sent", {**receipt, "text": ctx.args["text"]}, things=[chat])
        return {"result": receipt}

    async def connect(self):
        identity = await self.client.request("GET", "/account/whoami")
        if identity.get("user_id") != self.user:
            raise MatrixError("Access token belongs to another account")

    async def poll(self):
        last_error = None
        while True:
            try:
                if not self.online:
                    await self.connect()
                await self.poll_once()
                online = True
                last_error = None
            except (MatrixError, OSError) as exc:
                online = False
                error = str(exc) if isinstance(exc, MatrixError) else "Cannot persist Matrix cursor"
                if error != last_error:
                    self.space.emit("matrix.connection_failed", {"error": error}, source="outside")
                    last_error = error
            if online != self.online:
                self.online = online
                self.space.emit("matrix.online", {"online": online, "user": self.user},
                                things=["account"], source="outside")
            if not online:
                await asyncio.sleep(10)

    async def serve(self, listen):
        listener = await self.space.listen(listen)
        task = asyncio.create_task(self.poll())
        if listener.address != "stdio":
            print(json.dumps({"space": listener.address}), flush=True)
        try:
            await self.space.wait_closed()
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--listen", default="ws://127.0.0.1:0")
    parser.add_argument("--owner")
    args = parser.parse_args(argv)
    config = json.loads(args.config.read_text()) if args.config else {}
    base = config.get("homeserver") or os.getenv("MATRIX_HOMESERVER", "")
    user = config.get("user_id") or os.getenv("MATRIX_USER_ID", "")
    token = os.getenv("MATRIX_ACCESS_TOKEN", "").strip()
    raw = config.get("rooms") or os.getenv("MATRIX_ROOMS", "")
    rooms = {r.strip() for r in raw.split(",") if r.strip()}
    if not token or not user.startswith("@") or not rooms or any(not r.startswith("!") for r in rooms):
        parser.error("Provide MATRIX_ACCESS_TOKEN, bot user ID and at least one room ID")
    try:
        client = Client(base, token)
    except ValueError as error:
        parser.error(str(error))
    directory = args.data or (args.config.parent if args.config else Path.cwd())
    directory.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(json.dumps([base, user, sorted(rooms)]).encode()).hexdigest()
    channel = MatrixSpace(client, user, rooms, directory / f"matrix-{key}.json", args.owner or config.get("identity"))
    asyncio.run(channel.serve(args.listen))
    return 0
