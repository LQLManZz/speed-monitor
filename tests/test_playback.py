import unittest
from unittest import mock

from speed_monitor import camera_worker
from speed_monitor.camera_worker import CameraWorker


class FakeStream:
    fps = 30.0

    def __init__(self, frames_read):
        self.frames_read = frames_read
        self.skipped = []

    def skip(self, n):
        self.skipped.append(n)
        self.frames_read += n


def run_sync(frames_read, elapsed_s, max_skip):
    stream, sleeps = FakeStream(frames_read), []
    with mock.patch.object(camera_worker.time, "monotonic", return_value=elapsed_s), \
            mock.patch.object(camera_worker.time, "sleep", side_effect=sleeps.append):
        CameraWorker._sync_playback(stream, 0.0, max_skip)
    return stream, sleeps


class PlaybackTest(unittest.TestCase):
    def test_ahead_of_real_time_waits(self):
        stream, sleeps = run_sync(frames_read=40, elapsed_s=1.0, max_skip=5)       # mục tiêu 30 frame
        self.assertEqual(stream.skipped, [])
        self.assertEqual(sleeps, [0.1])                                            # chờ, tối đa 0,1 giây

    def test_behind_accurate_mode_never_skips(self):
        stream, sleeps = run_sync(frames_read=10, elapsed_s=1.0, max_skip=0)       # chậm 20 frame
        self.assertEqual((stream.skipped, sleeps), ([], []))

    def test_behind_smooth_mode_skips_up_to_limit(self):
        stream, _ = run_sync(frames_read=10, elapsed_s=1.0, max_skip=5)
        self.assertEqual(stream.skipped, [5])

    def test_behind_by_less_than_a_frame_skips_nothing(self):
        stream, _ = run_sync(frames_read=29, elapsed_s=1.0 - 0.5 / 30, max_skip=5)
        self.assertEqual(stream.skipped, [])

    def test_max_skip_follows_the_switch(self):
        worker = CameraWorker()
        worker.smooth_playback = True
        self.assertGreater(worker._max_skip(), 0)
        worker.smooth_playback = False
        self.assertEqual(worker._max_skip(), 0)


if __name__ == "__main__":
    unittest.main()