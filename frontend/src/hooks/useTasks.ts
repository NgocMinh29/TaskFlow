import { useCallback, useEffect, useState } from "react";

import { taskService } from "../services/taskService";
import type { Task, TaskCreateRequest, TaskListResponse, TaskStatus } from "../types/task";

type UseTasksResult = {
  tasks: Task[];
  total: number;
  totalPages: number;
  isLoading: boolean;
  error: string | null;
  refresh: () => Promise<void>;
  createTask: (input: TaskCreateRequest) => Promise<void>;
  updateTaskStatus: (taskId: number, status: TaskStatus) => Promise<void>;
  deleteTask: (taskId: number) => Promise<void>;
};

export function useTasks(page: number, pageSize: number, token: string | null): UseTasksResult {
  const [tasksResponse, setTasksResponse] = useState<TaskListResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadTasks = useCallback(async (): Promise<void> => {
    if (!token) {
      setTasksResponse(null);
      setError("Missing authentication token.");
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await taskService.listTasks(token, {
        page,
        page_size: pageSize,
      });
      setTasksResponse(response);
    } catch (requestError) {
      const message = requestError instanceof Error ? requestError.message : "Failed to load tasks.";
      setError(message);
      setTasksResponse(null);
    } finally {
      setIsLoading(false);
    }
  }, [page, pageSize, token]);

  useEffect(() => {
    void loadTasks();
  }, [loadTasks]);

  const refresh = async (): Promise<void> => {
    await loadTasks();
  };

  const createTask = async (input: TaskCreateRequest): Promise<void> => {
    if (!token) {
      throw new Error("Missing authentication token.");
    }

    await taskService.createTask(token, input);
    await loadTasks();
  };

  const updateTaskStatus = async (taskId: number, status: TaskStatus): Promise<void> => {
    if (!token) {
      throw new Error("Missing authentication token.");
    }

    await taskService.updateTaskStatus(token, taskId, { status });
    await loadTasks();
  };

  const deleteTask = async (taskId: number): Promise<void> => {
    if (!token) {
      throw new Error("Missing authentication token.");
    }

    await taskService.deleteTask(token, taskId);
    await loadTasks();
  };

  return {
    tasks: tasksResponse?.items ?? [],
    total: tasksResponse?.total ?? 0,
    totalPages: tasksResponse?.total_pages ?? 0,
    isLoading,
    error,
    refresh,
    createTask,
    updateTaskStatus,
    deleteTask,
  };
}