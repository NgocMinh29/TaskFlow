import { requestJson } from "./apiClient";
import type {
  Task,
  TaskCreateRequest,
  TaskListParams,
  TaskListResponse,
  TaskStatus,
  TaskUpdateRequest,
} from "../types/task";

export const taskService = {
  listTasks(token: string, params: TaskListParams): Promise<TaskListResponse> {
    const query = new URLSearchParams();
    query.set("page", String(params.page ?? 1));
    query.set("page_size", String(params.page_size ?? 10));

    if (params.status) {
      query.set("status", params.status);
    }

    if (params.sort_by) {
      query.set("sort_by", params.sort_by);
    }

    if (params.sort_order) {
      query.set("sort_order", params.sort_order);
    }

    return requestJson<TaskListResponse>(`/tasks?${query.toString()}`, { method: "GET" }, token);
  },

  createTask(token: string, input: TaskCreateRequest): Promise<Task> {
    return requestJson<Task>("/tasks", {
      method: "POST",
      body: JSON.stringify(input),
    }, token);
  },

  updateTaskStatus(token: string, taskId: number, input: TaskUpdateRequest): Promise<Task> {
    return requestJson<Task>(`/tasks/${taskId}`, {
      method: "PATCH",
      body: JSON.stringify(input),
    }, token);
  },

  deleteTask(token: string, taskId: number): Promise<void> {
    return requestJson<void>(`/tasks/${taskId}`, {
      method: "DELETE",
    }, token);
  },
};

export type { TaskStatus };