# Replay runner recovery

Both linked Kanban jobs exited on a missing evidence parent directory before any model call. The replay parent now exists, and both jobs are scheduled for retry by the queued continuation under the same campaign lock. The first launches are infrastructure results and are retained in the job logs. Their tool contracts and prompts stay frozen.
