# Replay runner recovery

Both linked Kanban jobs exited on a missing evidence parent directory before any model call. The replay parent now exists, and both jobs are scheduled for retry by the queued continuation under the same campaign lock. The first launches are infrastructure results and are retained in the job logs. Their tool contracts and prompts stay frozen.

Some initial supervision launches reached the GPT-OSS supervisor but Codex CLI refused to write its output through the replay evidence symlink. Resolving the evidence directory before passing worker paths corrected the launcher. Those incomplete attempts are retained as infrastructure-invalid, then retried with the same rules and worker.

The one-shot Odyssey launch generated HTML. The local model-output parser returned a streamed format error during the repair trial after three revisions were verified. The partial trial remains in the evidence and the resume queue retries it from the frozen original input.
