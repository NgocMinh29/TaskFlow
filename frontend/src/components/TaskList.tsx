import type { Task, TaskStatus } from "../types/task";
import { TaskCard } from "./TaskCard";

type TaskListProps = {
  tasks: Task[];
  onUpdateStatus: (taskId: number, status: TaskStatus) => Promise<void>;
  onDelete: (taskId: number) => Promise<void>;
};

export function TaskList({ tasks, onUpdateStatus, onDelete }: TaskListProps): JSX.Element {
  if (tasks.length === 0) {
    return <p className="empty-state">No tasks yet.</p>;
  }

  return (
    <div className="task-list">
      {tasks.map((task) => (
        <TaskCard key={task.id} task={task} onUpdateStatus={onUpdateStatus} onDelete={onDelete} />
      ))}
    </div>
  );
}