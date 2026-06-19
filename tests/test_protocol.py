# -*- coding: utf-8 -*-
"""
protocol.py 单元测试
"""

import struct
import pytest
from digitalHuman.protocol import (
    eventStreamText, eventStreamDone, eventStreamError, eventStreamThink,
    eventStreamConversationId, eventStreamResponse,
    struct_message, parse_message,
    RoleMessage, TextMessage, AudioMessage,
    ROLE_TYPE, EVENT_TYPE, RESPONSE_CODE,
    ACTION_HEADER_SIZE, PROTOCOL_HEADER_SIZE,
)


class TestSSEEventStream:
    """SSE 事件流格式测试"""

    def test_eventStreamText(self):
        result = eventStreamText("你好")
        assert "event: TEXT" in result
        assert "data: 你好" in result
        assert result.endswith("\n\n")

    def test_eventStreamDone(self):
        result = eventStreamDone()
        assert "event: DONE" in result
        assert "data: Done" in result

    def test_eventStreamError(self):
        result = eventStreamError("出错了")
        assert "event: ERROR" in result
        assert "data: 出错了" in result

    def test_eventStreamThink(self):
        result = eventStreamThink("让我想想")
        assert "event: THINK" in result
        assert "data: 让我想想" in result

    def test_eventStreamConversationId(self):
        result = eventStreamConversationId("abc-123")
        assert "event: CONVERSATION_ID" in result
        assert "data: abc-123" in result

    def test_eventStreamResponse_generic(self):
        result = eventStreamResponse(EVENT_TYPE.TEXT, "测试")
        assert "event: TEXT" in result
        assert "data: 测试" in result

    def test_multiline_data_escaped(self):
        result = eventStreamText("第一行\n第二行")
        # protocol.py 会将 \n 替换为 \\n
        assert "\\n" in result


class TestBinaryProtocol:
    """WebSocket 二进制协议测试"""

    def test_struct_message_string(self):
        data = struct_message("PING", "hello")
        action, payload = parse_message(data)
        assert action == "PING"
        assert payload == b"hello"

    def test_struct_message_bytes(self):
        data = struct_message("TEST", b"\x00\x01\x02")
        action, payload = parse_message(data)
        assert action == "TEST"
        assert payload == b"\x00\x01\x02"

    def test_struct_message_empty_payload(self):
        data = struct_message("PING", "")
        action, payload = parse_message(data)
        assert action == "PING"
        assert payload == b""

    def test_header_size(self):
        assert ACTION_HEADER_SIZE == 18
        assert PROTOCOL_HEADER_SIZE == 22  # 18 + 4

    def test_struct_message_header_format(self):
        data = struct_message("TEST", "abc")
        # 前 18 字节是 action
        action_bytes = data[:18]
        assert action_bytes == "TEST".ljust(18).encode("utf-8")
        # 接下来 4 字节是 payload 长度
        length = struct.unpack(">I", data[18:22])[0]
        assert length == 3

    def test_parse_message_too_short(self):
        with pytest.raises(ValueError, match="too short"):
            parse_message(b"short")

    def test_parse_message_size_mismatch(self):
        # 构造一个长度不匹配的消息
        header = struct.pack(">18sI", "TEST".ljust(18).encode(), 100)
        with pytest.raises(ValueError, match="size mismatch"):
            parse_message(header + b"short")


class TestPydanticModels:
    """Pydantic 模型测试"""

    def test_RoleMessage(self):
        msg = RoleMessage(role=ROLE_TYPE.USER, content="你好")
        assert msg.role == "user"
        assert msg.content == "你好"

    def test_RoleMessage_system(self):
        msg = RoleMessage(role=ROLE_TYPE.SYSTEM, content="你是导游")
        assert msg.role == "system"

    def test_TextMessage(self):
        msg = TextMessage(data="测试文本")
        assert msg.data == "测试文本"

    def test_TextMessage_empty(self):
        msg = TextMessage()
        assert msg.data is None

    def test_AudioMessage_defaults(self):
        msg = AudioMessage()
        assert msg.type == "wav"
        assert msg.sampleRate == 16000
        assert msg.sampleWidth == 2

    def test_RoleMessage_str(self):
        msg = RoleMessage(role=ROLE_TYPE.USER, content="test")
        s = str(msg)
        assert "Message(" in s
