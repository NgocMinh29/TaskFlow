import { useEffect, useState, type ChangeEvent } from "react";

import type { Task, TaskStatus } from "../types/task";

type TaskCardProps = {
  task: Task;
  onUpdateStatus: (taskId: number, status: TaskStatus) => Promise<void>;
  onDelete: (taskId: number) => Promise<void>;
};

export function TaskCard({ task, onUpdateStatus, onDelete }: TaskCardProps): JSX.Element {
  const [status, setStatus] = useState<TaskStatus>(task.status);
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    setStatus(task.status);
  }, [task.status]);

  const handleUpdate = async (): Promise<void> => {
    setIsSaving(true);
    try {
      await onUpdateStatus(task.id, status);
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async (): Promise<void> => {
    setIsDeleting(true);
    try {
      await onDelete(task.id);
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <article className="card task-card">
      <div className="task-card-main">
        <div>
          <h3>{task.title}</h3>
          <p className="muted">{task.description || "No description"}</p>
        </div>
        <span className="task-status">{task.status}</span>
      </div>

      <div className="task-card-controls">
        <label className="field inline-field">
          <span>Status</span>
          <select value={status} onChange={(event: ChangeEvent<HTMLSelectElement>) => setStatus(event.target.value as TaskStatus)}>
            <option value="TODO">TODO</option>
            <option value="IN_PROGRESS">IN_PROGRESS</option>
            <option value="DONE">DONE</option>
          </select>
        </label>

        <div className="button-row">
          <button type="button" className="button button-secondary" onClick={handleUpdate} disabled={isSaving}>
            {isSaving ? "Updating..." : "Update Status"}
          </button>
          <button type="button" className="button button-danger" onClick={handleDelete} disabled={isDeleting}>
            {isDeleting ? "Deleting..." : "Delete"}
          </button>
        </div>
      </div>
    </article>
  );
}