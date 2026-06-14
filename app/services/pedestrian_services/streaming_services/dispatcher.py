# import asyncio
# import threading

# from app.realtime.connection_manager import (
#     connection_manager,
# )

# from app.realtime.frame_queue import (
#     frame_queue_manager,
# )


# class StreamDispatcher:

#     def __init__(self):

#         self.running_dispatchers = {}

#         self.dispatcher_threads = {}

#     async def dispatcher_loop(
#         self,
#         stream_id: str,
#     ):

#         print(f"[DISPATCHER LOOP STARTED] {stream_id}")

#         while self.running_dispatchers.get(stream_id):

#             try:

#                 frame = frame_queue_manager.get_frame(stream_id)

#                 if frame is None:

#                     await asyncio.sleep(0.01)

#                     continue

#                 print(f"[FRAME RECEIVED BY DISPATCHER] {stream_id}")

#                 await connection_manager.broadcast(
#                     stream_id,
#                     frame,
#                 )

#                 print(f"[FRAME BROADCASTED] {stream_id}")

#             except Exception as e:

#                 print(f"[DISPATCHER ERROR] {e}")

#                 await asyncio.sleep(0.1)

#     def start_dispatcher(
#         self,
#         stream_id: str,
#     ):

#         if stream_id in self.running_dispatchers:

#             return

#         self.running_dispatchers[stream_id] = True

#         def run_dispatcher():

#             loop = asyncio.new_event_loop()

#             asyncio.set_event_loop(loop)

#             loop.run_until_complete(self.dispatcher_loop(stream_id))

#         thread = threading.Thread(
#             target=run_dispatcher,
#             daemon=True,
#         )

#         thread.start()

#         self.dispatcher_threads[stream_id] = thread

#         print(f"[DISPATCHER THREAD STARTED] {stream_id}")

#     def stop_dispatcher(
#         self,
#         stream_id: str,
#     ):

#         self.running_dispatchers[stream_id] = False

#         print(f"[DISPATCHER STOPPED] {stream_id}")


# stream_dispatcher = StreamDispatcher()


import asyncio

from app.services.pedestrian_services.streaming_services.connection_manager import (
    connection_manager,
)

from app.services.pedestrian_services.streaming_services.frame_queue import (
    frame_queue_manager,
)


class StreamDispatcher:

    def __init__(self):

        self.running_dispatchers = {}

    async def dispatcher_loop(
        self,
        stream_id: str,
    ):

        print(f"[DISPATCHER STARTED] {stream_id}")

        self.running_dispatchers[stream_id] = True

        while self.running_dispatchers.get(stream_id):

            try:

                frame = await frame_queue_manager.get_frame(
                    stream_id,
                )

                print(f"[FRAME RECEIVED] {stream_id}")

                await connection_manager.broadcast(
                    stream_id,
                    frame,
                )

                print(f"[FRAME SENT TO CLIENTS] {stream_id}")

            except Exception as e:

                print(f"[DISPATCHER ERROR] {e}")

                await asyncio.sleep(0.01)

    def stop_dispatcher(
        self,
        stream_id: str,
    ):

        self.running_dispatchers[stream_id] = False

        print(f"[DISPATCHER STOPPED] {stream_id}")


stream_dispatcher = StreamDispatcher()
