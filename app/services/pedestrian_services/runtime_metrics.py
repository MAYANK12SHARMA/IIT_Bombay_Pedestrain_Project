import time


class RuntimeMetrics:

    @staticmethod
    def calculate_progress(
        processed_frames: int,
        total_frames: int,
    ) -> float:

        if total_frames <= 0:
            return 0.0

        return round(
            (processed_frames / total_frames) * 100,
            2,
        )

    @staticmethod
    def calculate_eta(
        start_time: float,
        processed_frames: int,
        total_frames: int,
    ) -> int:

        if processed_frames <= 0:
            return 0

        elapsed_time = time.time() - start_time

        avg_frame_time = elapsed_time / processed_frames

        remaining_frames = total_frames - processed_frames

        eta_seconds = int(remaining_frames * avg_frame_time)

        return max(0, eta_seconds)

    @staticmethod
    def calculate_fps(
        start_time: float,
        processed_frames: int,
    ) -> float:

        elapsed = time.time() - start_time

        if elapsed <= 0:
            return 0.0

        return round(
            processed_frames / elapsed,
            2,
        )
