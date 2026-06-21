import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { Navbar } from "../components/Navbar";
import { TaskForm } from "../components/TaskForm";
import { TaskList } from "../components/TaskList";
import { useAuth } from "../hooks/useAuth";
import { ApiError } from "../services/apiClient";
import { taskService } from "../services/taskService";
import type { Task, TaskCreateRequest, TaskStatus } from "../types/task";

const PAGE_SIZE = 10;

export function DashboardPage(): JSX.Element {
  const navigate = useNavigate();
  const { token, user, logout } = useAuth();
  const [page, setPage] = useState(1);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadTasks(): Promise<void> {
    if (!token) {
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await taskService.listTasks(token, {
        page,
        page_size: PAGE_SIZE,
        sort_by: "created_at",
        sort_order: "desc",
      });
      setTasks(response.items);
      setTotal(response.total);
      setTotalPages(response.total_pages);
    } catch (loadError) {
      if (loadError instanceof ApiError && loadError.status === 401) {
        logout();
      }
      setError(loadError instanceof Error ? loadError.message : "Unable to load tasks");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleCreateTask(input: TaskCreateRequest): Promise<void> {
    if (!token) {
      return;
    }

    await taskService.createTask(token, input);
    setPage(1);
    await loadTasks();
  }

  async function handleUpdateStatus(taskId: number, status: TaskStatus): Promise<void> {
    if (!token) {
      return;
    }

    await taskService.updateTaskStatus(token, taskId, { status });
    await loadTasks();
  }

  async function handleDeleteTask(taskId: number): Promise<void> {
    if (!token) {
      return;
    }

    await taskService.deleteTask(token, taskId);
    await loadTasks();
  }

  useEffect(() => {
    void loadTasks();
  }, [page, token]);

  const handleLogout = (): void => {
    logout();
    navigate("/login", { replace: true });
  };

  return (
    <div className="app-shell">
      <Navbar user={user} onLogout={handleLogout} />

      <main className="dashboard-grid">
        <section className="stack">
          <TaskForm onSubmit={handleCreateTask} />
        </section>

        <section className="stack">
          <div className="section-header">
            <h2>Your Tasks</h2>
            <div className="pagination-info">
              <span>Total: {total}</span>
              <span>
                Page {page} of {totalPages || 1}
              </span>
            </div>
          </div>

          {error ? <p className="error-text">{error}</p> : null}
          {isLoading ? <p className="muted">Loading tasks...</p> : null}

          {!isLoading ? <TaskList tasks={tasks} onUpdateStatus={handleUpdateStatus} onDelete={handleDeleteTask} /> : null}

          <div className="pagination-controls">
            <button type="button" className="button button-secondary" onClick={() => setPage((current) => current - 1)} disabled={page <= 1}>
              Previous
            </button>
            <button
              type="button"
              className="button button-secondary"
              onClick={() => setPage((current) => current + 1)}
              disabled={totalPages === 0 || page >= totalPages}
            >
              Next
            </button>
          </div>
        </section>
      </main>
    </div>
  );
}