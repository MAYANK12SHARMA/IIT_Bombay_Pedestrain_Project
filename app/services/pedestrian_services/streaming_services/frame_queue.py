# from queue import Queue, Empty


# class FrameQueueManager:

#     def __init__(self):

#         self.queues = {}

#     def get_queue(
#         self,
#         stream_id: str,
#     ) -> Queue:

#         if stream_id not in self.queues:

#             self.queues[stream_id] = Queue(maxsize=2)

#         return self.queues[stream_id]

#     def put_frame(
#         self,
#         stream_id: str,
#         frame: bytes,
#     ):

#         queue = self.get_queue(stream_id)

#         # =====================================
#         # DROP OLD FRAME
#         # =====================================

#         if queue.full():

#             try:
#                 queue.get_nowait()
#             except:
#                 pass

#         queue.put(frame)

#     def get_frame(
#         self,
#         stream_id: str,
#         timeout=1,
#     ):

#         queue = self.get_queue(stream_id)

#         try:

#             return queue.get(timeout=timeout)

#         except Empty:

#             return None

#     def remove_stream(
#         self,
#         stream_id: str,
#     ):

#         if stream_id in self.queues:

#             del self.queues[stream_id]


# frame_queue_manager = FrameQueueManager()

import asyncio


class FrameQueueManager:

    def __init__(self):

        self.queues = {}

    def get_queue(
        self,
        stream_id: str,
    ):

        if stream_id not in self.queues:

            self.queues[stream_id] = asyncio.Queue(maxsize=2)

        return self.queues[stream_id]

    async def put_frame(
        self,
        stream_id: str,
        frame,
    ):

        queue = self.get_queue(stream_id)

        if queue.full():

            try:
                queue.get_nowait()
            except:
                pass

        await queue.put(frame)

    async def get_frame(
        self,
        stream_id: str,
    ):

        queue = self.get_queue(stream_id)

        return await queue.get()

    def remove_stream(
        self,
        stream_id: str,
    ):

        if stream_id in self.queues:

            del self.queues[stream_id]


frame_queue_manager = FrameQueueManager()
