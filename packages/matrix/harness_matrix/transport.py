"""Matrix Client-Server v3 transport. Never follow redirects with credentials."""

import asyncio
import json
from http.client import HTTPSConnection, HTTPException
from urllib.parse import quote, urlencode, urlsplit


class MatrixError(Exception):
    """A sanitized failure suitable for an ASP receipt."""


class Client:
    def __init__(self, homeserver, token):
        url = urlsplit(homeserver)
        if url.scheme != "https" or not url.hostname or url.username is not None or url.query or url.fragment:
            raise ValueError("Expected an HTTPS Matrix homeserver URL without credentials, query or fragment")
        self.host = url.hostname
        self.port = url.port
        self.base = url.path.rstrip("/") + "/_matrix/client/v3"
        self.token = token

    def _request(self, method, path, body):
        conn = HTTPSConnection(self.host, self.port, timeout=40)
        try:
            conn.request(method, self.base + path, body, {
                "Authorization": "Bearer " + self.token, "Content-Type": "application/json",
            })
            response = conn.getresponse()
            return response.status, response.getheader("Retry-After"), response.read()
        finally:
            conn.close()

    async def request(self, method, path, content=None):
        body = json.dumps(content).encode() if content is not None else None
        for attempt in range(3):
            delay = 2 ** attempt
            try:
                status, retry, raw = await asyncio.to_thread(self._request, method, path, body)
            except (OSError, HTTPException):
                error = "Matrix connection failed"
            else:
                if status == 200:
                    try:
                        data = json.loads(raw)
                    except (ValueError, UnicodeError):
                        raise MatrixError("Invalid Matrix response") from None
                    if not isinstance(data, dict):
                        raise MatrixError("Expected a Matrix object")
                    return data
                error = f"Matrix HTTP {status}"
                if status != 429 and status < 500:
                    raise MatrixError(error)
                if retry and retry.isdecimal():
                    delay = int(retry)
            if attempt == 2 or delay > 60:
                raise MatrixError(error)
            await asyncio.sleep(delay)

    async def sync(self, since, rooms):
        room_filter = {"rooms": sorted(rooms), "timeline": {"types": ["m.room.message"]}}
        room_filter["state"] = {"types": ["m.room.encryption"]}
        room_filter["timeline"]["types"].append("m.room.encryption")
        if since is None:
            # Establish a live cursor without waking the agent on room history.
            room_filter["timeline"]["limit"] = 0
        query = {"timeout": 25000, "filter": json.dumps({"room": room_filter})}
        if since is not None:
            query["since"] = since
        return await self.request("GET", "/sync?" + urlencode(query))

    async def send(self, room, text, txn, reply_to=None):
        content = {"msgtype": "m.text", "body": text}
        if reply_to:
            content["m.relates_to"] = {"m.in_reply_to": {"event_id": reply_to}}
        path = f"/rooms/{quote(room, safe='')}/send/m.room.message/{txn}"
        receipt = await self.request("PUT", path, content)
        if not isinstance(receipt.get("event_id"), str) or not receipt["event_id"]:
            raise MatrixError("Missing Matrix event ID")
        return receipt["event_id"]
