"""Offline Matrix transport and ASP integration checks."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch
from urllib.parse import parse_qs, urlsplit

from agent_space import End, Participant, generate_key
from agent_space.space import Refused

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness_matrix.space import MatrixSpace, main
from harness_matrix.transport import Client, MatrixError

ROOM = "!a/b:example.org"
BOT = "@bot:example.org"
EVENT = {"type": "m.room.message", "sender": "@alice:example.org", "event_id": "$one",
         "content": {"msgtype": "m.text", "body": "Hi", "m.mentions": {"user_ids": [BOT]}}}


def page(token, *events):
    return 200, None, json.dumps({"next_batch": token, "rooms": {"join": {
        ROOM: {"timeline": {"events": events}},
        "!other:example.org": {"timeline": {"events": [{**EVENT, "event_id": "$other"}]}},
    }}}).encode()


class MatrixTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cursor = Path(folder.name) / "matrix.since"
        self.api = Client("https://example.org", "secret-token")
        self.api._request = Mock()
        self.channel = MatrixSpace(self.api, BOT, {ROOM}, self.cursor)

    async def test_resume_filter_and_advance(self):
        self.api._request.side_effect = [
            page("start+/", EVENT),
            page("second", {**EVENT, "sender": BOT, "event_id": "$echo"},
                 {**EVENT, "content": {"msgtype": "m.notice", "body": "skip"}},
                 {**EVENT, "content": []}, EVENT, EVENT),
            page("third"),
        ]
        await self.channel.poll_once()
        self.assertFalse(self.channel.messages)
        restarted = MatrixSpace(self.api, BOT, {ROOM}, self.cursor)
        with patch.object(restarted.space, "emit") as emit:
            await restarted.poll_once()
            await restarted.poll_once()
        emit.assert_called_once()
        payload = emit.call_args.args[1]
        self.assertTrue(payload["addressed"])
        self.assertFalse(payload["owner"])
        self.assertEqual(payload["message"], "msg:$one")
        queries = [parse_qs(urlsplit(call.args[1]).query) for call in self.api._request.call_args_list]
        self.assertNotIn("since", queries[0])
        self.assertEqual(queries[1]["since"], ["start+/"])
        self.assertEqual(queries[2]["since"], ["second"])
        self.assertEqual(json.loads(self.cursor.read_text())["since"], "third")

    async def test_bad_page_retains_cursor(self):
        self.api._request.side_effect = [page("good"), (200, None, b"{}")]
        await self.channel.poll_once()
        with self.assertRaises(MatrixError):
            await self.channel.poll_once()
        self.assertEqual(json.loads(self.cursor.read_text())["since"], "good")

    async def test_asp_reply_retries_same_transaction_and_refuses_unknown_rooms(self):
        listener = await self.channel.space.listen("ws://127.0.0.1:0")
        self.addAsyncCleanup(self.channel.space.close)
        member = await Participant.connect(listener.address, key=generate_key())
        self.addAsyncCleanup(member.close)
        await member.join("member")
        self.channel.online = True
        self.channel.receive(ROOM, EVENT)
        self.api._request.side_effect = [(429, "1", b""), TimeoutError(), (200, None, b'{"event_id":"$sent"}'),
                                         (200, None, b'{"event_id":"$two"}')]
        with patch("harness_matrix.transport.asyncio.sleep", new_callable=AsyncMock):
            result = await member.act("matrix.reply", "msg:$one", {"text": "answer"})
        self.assertEqual(result.end, End.DONE, result)
        self.assertEqual(result.result["message_id"], "$sent")
        sent = await member.act("matrix.send", "group:" + ROOM, {"text": "answer"})
        self.assertEqual(sent.end, End.DONE)
        for verb, obj in [("send", "group:!other:example.org"), ("reply", "msg:$missing")]:
            denied = await member.act("matrix." + verb, obj, {"text": "answer"})
            self.assertEqual(denied.end, End.REFUSED)
        first, second, third, fourth = self.api._request.call_args_list
        self.assertEqual(first, second)
        self.assertEqual(first, third)
        self.assertNotEqual(first.args[1], fourth.args[1])
        self.assertTrue(first.args[1].startswith("/rooms/%21a%2Fb%3Aexample.org/send/m.room.message/"))
        self.assertEqual(json.loads(first.args[2])["m.relates_to"]["m.in_reply_to"]["event_id"], "$one")

    async def test_no_redirect_or_token_in_error(self):
        self.api._request.return_value = 302, None, b"secret-token"
        with self.assertRaisesRegex(MatrixError, "^Matrix HTTP 302$"):
            await self.api.sync(None, {ROOM})
        self.api._request.assert_called_once()

    def test_owner_and_configuration(self):
        with self.assertRaises(Refused):
            self.channel.admit({"role": "owner", "participant": "stranger"})
        with self.assertRaises(ValueError):
            Client("http://example.org", "secret-token")
        with patch.dict("os.environ", {"MATRIX_HOMESERVER": "https://example.org",
                                      "MATRIX_USER_ID": BOT, "MATRIX_ROOMS": ROOM,
                                      "MATRIX_ACCESS_TOKEN": "secret-token"}, clear=True):
            with patch.object(MatrixSpace, "serve", autospec=True) as serve:
                self.assertEqual(main(["--data", str(self.cursor.parent)]), 0)
                self.assertEqual(serve.call_args.args[0].rooms, {ROOM})

    async def test_token_must_match_bot(self):
        self.api._request.return_value = 200, None, b'{"user_id":"@another:example.org"}'
        with self.assertRaisesRegex(MatrixError, "another account"):
            await self.channel.connect()

    async def test_encryption_survives_restart_and_blocks_plaintext(self):
        self.api._request.side_effect = [page("one"), page("two", {"type": "m.room.encryption"}, EVENT)]
        await self.channel.poll_once()
        await self.channel.poll_once()
        self.assertFalse(self.channel.messages)
        restarted = MatrixSpace(self.api, BOT, {ROOM}, self.cursor)
        restarted.online = True
        with self.assertRaises(Refused):
            await restarted.deliver(Mock(verb="matrix.send", object="group:" + ROOM))
        self.assertEqual(self.api._request.call_count, 2)
