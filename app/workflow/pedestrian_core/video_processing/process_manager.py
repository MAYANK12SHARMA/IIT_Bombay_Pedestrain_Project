from threading import Lock


class ProgressManager:

    def __init__(self):

        self.jobs = {}

        self.lock = Lock()

    def initialize(
        self,
        job_id: str,
        total_frames: int,
    ):

        with self.lock:

            self.jobs[job_id] = {
                "status": "processing",
                "progress": 0,
                "processed_frames": 0,
                "total_frames": total_frames,
                "eta": 0,
            }

    def update(
        self,
        job_id: str,
        processed_frames: int,
        total_frames: int,
        eta: int,
    ):

        with self.lock:

            self.jobs[job_id] = {
                "status": "processing",
                "progress": round(
                    processed_frames
                    * 100
                    / total_frames,
                    2,
                ),
                "processed_frames": processed_frames,
                "total_frames": total_frames,
                "eta": eta,
            }

    def complete(self, job_id: str):

        with self.lock:

            if job_id in self.jobs:

                self.jobs[job_id]["status"] = "completed"

                self.jobs[job_id]["progress"] = 100

    def remove(self, job_id: str):

        self.jobs.pop(job_id, None)

    def get(self, job_id: str):

        return self.jobs.get(job_id)


progress_manager = ProgressManager()