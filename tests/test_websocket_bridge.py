#!/usr/bin/env python3
# Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
# Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
# SPDX-License-Identifier: CC0-1.0

"""
Unit and Integration Tests for MR1 WebSocket Bridge
===================================================
Verifies:
- Binary frame chunk packing (`get_binary_frame_chunk`).
- Client registration, unregistration, and broadcast error handling.
- Mock DaqClient integration and WebSocket streaming server execution.
"""

import unittest
from unittest.mock import Mock, patch
from concurrent.futures import ThreadPoolExecutor
import struct
import time
import threading
import sys
import os
from websockets.sync.client import connect

# Add scripts directory to path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import websocket_bridge
import daq_client


class TestWebSocketBridgeUnit(unittest.TestCase):
    """Unit tests for binary packing and client management functions."""

    def test_get_binary_frame_chunk(self):
        timestamp_us = 1234567890123
        samples_pa = [1200.5, -345.2, 0.0, 50.1]

        chunk = websocket_bridge.get_binary_frame_chunk(timestamp_us, samples_pa)
        expected_len = 8 + 4 * len(samples_pa)
        self.assertEqual(len(chunk), expected_len)

        unpacked = struct.unpack(f"<Q{len(samples_pa)}f", chunk)
        self.assertEqual(unpacked[0], timestamp_us)
        for original, parsed in zip(samples_pa, unpacked[1:]):
            self.assertAlmostEqual(original, parsed, places=4)

    def test_client_registration(self):
        class MockClient:
            pass

        mock_ws = MockClient()
        websocket_bridge.register_client(mock_ws)
        self.assertIn(mock_ws, websocket_bridge._connected_clients)

        websocket_bridge.unregister_client(mock_ws)
        self.assertNotIn(mock_ws, websocket_bridge._connected_clients)

    def test_batch_preserves_samples_and_splits_at_discontinuities(self):
        client = daq_client.DaqClient(port="MOCK", is_mock=True)
        frames = []
        # Consecutive frames across uint32 rollover, a dropped frame, then a clock jump.
        for index, ts in [(0xFFFFFFFF, 2**32 - 640), (0, 0), (2, 1280), (3, 2560)]:
            frames.append(daq_client.StreamFrame(
                daq_client.STREAM_MAGIC_WORD, index, ts, 64, 0, tuple(range(64)), 0
            ))

        def next_frame(timeout):
            frame = frames.pop(0)
            client.is_running = bool(frames)
            return frame

        client.connect = Mock()
        client.start_streaming = Mock()
        client.stop_streaming = Mock()
        client.disconnect = Mock()
        client.is_running = True
        client.frame_queue.get = next_frame
        with patch.object(websocket_bridge, "broadcast_binary_chunk") as send:
            websocket_bridge.listen_to_mr1(client)
        samples = [daq_client.raw_to_current(s) * 1e12 for s in range(64)]
        self.assertEqual([call.args[0] for call in send.call_args_list], [
            struct.pack("<Q128f", 2**32 - 640, *(samples * 2)),
            struct.pack("<Q64f", 1280, *samples),
            struct.pack("<Q64f", 2560, *samples),
        ])


class TestWebSocketBridgeIntegration(unittest.TestCase):
    """Integration test checking live WebSocket server with mock DaqClient."""

    def test_mock_websocket_streaming(self):
        host = "127.0.0.1"
        server = websocket_bridge.run_websocket_server(host, 0)
        ws_port = server.socket.getsockname()[1]
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()

        def client_reader(ws):
            chunks = []
            while True:
                msg = ws.recv(timeout=5)
                if msg == "test complete":
                    return chunks
                if isinstance(msg, bytes):
                    chunks.append(msg)

        try:
            with connect(f"ws://{host}:{ws_port}") as ws, ThreadPoolExecutor(1) as pool:
                reader = pool.submit(client_reader, ws)
                mock_client = daq_client.DaqClient(port="MOCK", is_mock=True)
                websocket_bridge.listen_to_mr1(mock_client, duration_sec=1)
                websocket_bridge.broadcast_message("test complete")
                chunks = reader.result()

            self.assertTrue(chunks)
            self.assertEqual(len(chunks[0]), 8 + 1024 * 4)
            received = 0
            for chunk in chunks:
                timestamp_us, = struct.unpack_from("<Q", chunk)
                self.assertEqual(timestamp_us, received * 10)
                received += (len(chunk) - 8) // 4
            self.assertAlmostEqual(received, 100_000, delta=5_000)
            self.assertEqual(mock_client.queue_dropped_frames, 0)
        finally:
            server.shutdown()
            server_thread.join(timeout=1.0)

    def test_mock_websocket_custom_batching(self):
        host = "127.0.0.1"
        ws_port = 8786

        # Start WebSocket server
        server = websocket_bridge.run_websocket_server(host, ws_port)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()

        ws_url = f"ws://{host}:{ws_port}"
        received_chunks = []

        def client_reader(ws):
            try:
                for _ in range(5):
                    data = ws.recv(timeout=1.0)
                    if isinstance(data, bytes):
                        received_chunks.append(data)
            except Exception:
                pass

        try:
            with connect(ws_url) as ws:
                reader_thread = threading.Thread(target=client_reader, args=(ws,), daemon=True)
                reader_thread.start()

                # Run mock listen_to_mr1 for 0.5s with batch_frames=4 (256 samples)
                mock_client = daq_client.DaqClient(port="MOCK", is_mock=True)
                websocket_bridge.listen_to_mr1(mock_client, duration_sec=0.5, batch_frames=4)

                reader_thread.join(timeout=1.0)

            self.assertGreater(len(received_chunks), 0)

            first_chunk = received_chunks[0]
            self.assertEqual(len(first_chunk), 8 + 256 * 4)  # 8 bytes timestamp + 256 * float32
            timestamp_us, *samples = struct.unpack("<Q256f", first_chunk)
            self.assertGreaterEqual(timestamp_us, 0)
            self.assertEqual(len(samples), 256)

        finally:
            server.shutdown()
            server_thread.join(timeout=1.0)

    def test_mock_websocket_bidirectional_commands_and_telemetry(self):
        host = "127.0.0.1"
        ws_port = 8787

        # Start WebSocket server
        server = websocket_bridge.run_websocket_server(host, ws_port)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()

        ws_url = f"ws://{host}:{ws_port}"
        telemetry_messages = []

        try:
            mock_client = daq_client.DaqClient(port="MOCK", is_mock=True)
            daq_thread = threading.Thread(
                target=websocket_bridge.listen_to_mr1,
                args=(mock_client,),
                kwargs={"duration_sec": 1.0, "batch_frames": 4},
                daemon=True
            )
            daq_thread.start()
            time.sleep(0.15)

            with connect(ws_url) as ws:
                # 1. Send set_bias command
                import json
                ws.send(json.dumps({"cmd": "set_bias", "bias_mv": 320.0}))
                time.sleep(0.1)
                self.assertEqual(mock_client.serial_port.bias_mv, 320.0)

                # 2. Send emergency_stop command
                ws.send(json.dumps({"cmd": "emergency_stop"}))
                time.sleep(0.1)
                self.assertEqual(mock_client.serial_port.bias_mv, 0.0)

                # 3. Receive telemetry JSON
                deadline = time.monotonic() + 1.0
                while time.monotonic() < deadline:
                    try:
                        msg = ws.recv(timeout=max(0, deadline - time.monotonic()))
                        if isinstance(msg, str):
                            data = json.loads(msg)
                            if data.get("type") == "telemetry":
                                telemetry_messages.append(data)
                                break
                    except TimeoutError:
                        break

            self.assertGreater(len(telemetry_messages), 0)
            self.assertIn("temperature_c", telemetry_messages[0])
            self.assertIn("cis_pressure_psi", telemetry_messages[0])
            self.assertIn("trans_pressure_psi", telemetry_messages[0])
            self.assertIn("weep_leak_detected", telemetry_messages[0])

            daq_thread.join(timeout=2.0)
        finally:
            server.shutdown()
            server_thread.join(timeout=1.0)


if __name__ == "__main__":
    unittest.main()
