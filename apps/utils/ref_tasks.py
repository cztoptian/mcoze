import asyncio


class RefTasks:
    def __init__(self, *, logger_done=None):
        self.tasks = set()
        self.logger_done = logger_done

    def create_task(self, coro, *, name: str | None = None, context=None):
        task = asyncio.create_task(coro, name=name, context=context)
        task.add_done_callback(self.on_task_done)
        self.tasks.add(task)
        return task

    def on_task_done(self, task):
        self.tasks.discard(task)
        try:
            task.result()
        except asyncio.CancelledError:
            pass
        except Exception as ex:
            if self.logger_done:
                self.logger_done.exception(f'Exception raised by task => {task}')
            else:
                raise ex

    def __lshift__(self, other):
        self.create_task(other)


async_task_manager = RefTasks()
