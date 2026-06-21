export type TaskStatus = "TODO" | "IN_PROGRESS" | "DONE";

export type Task = {
  id: number;
  title: string;
  description: string | null;
  status: TaskStatus;
  created_at: string;
  updated_at: string;
};

export type TaskCreateRequest = {
  title: string;
  description?: string | null;
  status: TaskStatus;
};

export type TaskUpdateRequest = {
  status: TaskStatus;
};

export type TaskListParams = {
  page?: number;
  page_size?: number;
  status?: TaskStatus;
  sort_by?: "created_at" | "updated_at";
  sort_order?: "asc" | "desc";
};

export type TaskListResponse = {
  items: Task[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
};