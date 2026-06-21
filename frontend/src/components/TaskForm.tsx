import { useState, type ChangeEvent, type FormEvent } from "react";

import type { TaskCreateRequest, TaskStatus } from "../types/task";

type TaskFormProps = {
  onSubmit: (task: TaskCreateRequest) => Promise<void>;
};

const DEFAULT_STATUS: TaskStatus = "TODO";

export function TaskForm({ onSubmit }: TaskFormProps): JSX.Element {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [status, setStatus] = useState<TaskStatus>(DEFAULT_STATUS);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
    event.preventDefault();
    setError(null);
    setIsSaving(true);

    try {
      await onSubmit({
        title,
        description: description.trim() ? description : null,
        status,
      });
      setTitle("");
      setDescription("");
      setStatus(DEFAULT_STATUS);
    } catch (submitError) {
      const message = submitError instanceof Error ? submitError.message : "Failed to create task.";
      setError(message);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <form className="card form" onSubmit={handleSubmit}>
      <h2>Create Task</h2>
      <label className="field">
        <span>Title</span>
        <input value={title} onChange={(event: ChangeEvent<HTMLInputElement>) => setTitle(event.target.value)} required maxLength={200} />
      </label>
      <label className="field">
        <span>Description</span>
        <textarea
          value={description}
          onChange={(event: ChangeEvent<HTMLTextAreaElement>) => setDescription(event.target.value)}
          rows={3}
          maxLength={5000}
        />
      </label>
      <label className="field">
        <span>Status</span>
        <select value={status} onChange={(event: ChangeEvent<HTMLSelectElement>) => setStatus(event.target.value as TaskStatus)}>
          <option value="TODO">TODO</option>
          <option value="IN_PROGRESS">IN_PROGRESS</option>
          <option value="DONE">DONE</option>
        </select>
      </label>
      {error ? <p className="error-text">{error}</p> : null}
      <button type="submit" className="button" disabled={isSaving}>
        {isSaving ? "Saving..." : "Create Task"}
      </button>
    </form>
  );
}