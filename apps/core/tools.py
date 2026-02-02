from apps.core.config import task_log
from apps.utils.ref_tasks import RefTasks

daemon_task = RefTasks(logger_done=task_log)
normal_task = RefTasks(logger_done=task_log)
