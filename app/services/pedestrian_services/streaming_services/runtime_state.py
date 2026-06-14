# from collections import defaultdict


# class RuntimeStateManager:

#     def __init__(self):

#         # =====================================
#         # IN-MEMORY RUNTIME STATES
#         # =====================================

#         self.runtime_states = defaultdict(dict)

#     # =====================================
#     # INITIALIZE
#     # =====================================

#     def initialize_job(
#         self,
#         job_id: str,
#         total_frames: int = 0,
#     ):

#         self.runtime_states[job_id] = {
#             "processed_frames": 0,
#             "total_frames": total_frames,
#             "progress_percent": 0.0,
#             "estimated_time_remaining": 0,
#             "fps": 0,
#             "status": "starting",
#         }

#     # =====================================
#     # UPDATE
#     # =====================================

#     def update_job(
#         self,
#         job_id: str,
#         **kwargs,
#     ):

#         if job_id not in self.runtime_states:
#             return

#         self.runtime_states[job_id].update(kwargs)

#     # =====================================
#     # GET
#     # =====================================

#     def get_job(
#         self,
#         job_id: str,
#     ):

#         return self.runtime_states.get(
#             job_id,
#             {},
#         )

#     # =====================================
#     # REMOVE
#     # =====================================

#     def remove_job(
#         self,
#         job_id: str,
#     ):

#         if job_id in self.runtime_states:

#             del self.runtime_states[job_id]


# runtime_state_manager = RuntimeStateManager()


from collections import defaultdict
from threading import Lock


class RuntimeStateManager:

    def __init__(self):

        self.runtime_states = defaultdict(dict)

        self.lock = Lock()

    # =====================================
    # INITIALIZE
    # =====================================

    def initialize_job(
        self,
        job_id: str,
        total_frames: int = 0,
    ):

        with self.lock:

            self.runtime_states[job_id] = {
                "processed_frames": 0,
                "total_frames": total_frames,
                "progress_percent": 0.0,
                "estimated_time_remaining": 0,
                "fps": 0,
                "status": "processing",
            }

    # =====================================
    # UPDATE
    # =====================================

    def update_job(
        self,
        job_id: str,
        **kwargs,
    ):

        with self.lock:

            if job_id not in self.runtime_states:

                return

            self.runtime_states[job_id].update(kwargs)

    # =====================================
    # GET
    # =====================================

    def get_job(
        self,
        job_id: str,
    ):

        with self.lock:

            return self.runtime_states.get(
                job_id,
                {},
            )

    # =====================================
    # REMOVE
    # =====================================

    def remove_job(
        self,
        job_id: str,
    ):

        with self.lock:

            self.runtime_states.pop(
                job_id,
                None,
            )


runtime_state_manager = RuntimeStateManager()
