import { User } from './user.model';


export type TaskStatus = 'open' | 'in_progress' | 'blocked' | 'resolved';
export type TaskPriority = 'low' | 'medium' | 'high' | 'critical';
export type SprintStatus = 'planned' | 'active' | 'completed';

export const TASK_STATUSES: TaskStatus[] = ['open', 'in_progress', 'blocked', 'resolved'];
export const TASK_PRIORITIES: TaskPriority[] = ['low', 'medium', 'high', 'critical'];
export const SPRINT_STATUSES: SprintStatus[] = ['planned', 'active', 'completed'];

export const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  open: 'Open',
  in_progress: 'In Progress',
  blocked: 'Blocked',
  resolved: 'Resolved',
};

export const SPRINT_STATUS_LABELS: Record<SprintStatus, string> = {
  planned: 'Planned',
  active: 'Active',
  completed: 'Completed',
};

export interface Label {
  id: number;
  project_id: number;
  name: string;
  color: string;
  created_at: string;
}

export interface Sprint {
  id: number;
  project_id: number;
  name: string;
  goal: string | null;
  start_date: string | null;
  end_date: string | null;
  status: SprintStatus;
  task_count: number;
  created_at: string;
  updated_at: string;
}

export interface TaskRelation {
  id: number;
  title: string;
}

export interface Task {
  id: number;
  project_id: number;
  title: string;
  description?: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  assignee: User | null;
  reporter: User;
  sprint: Sprint | null;
  parent_task: TaskRelation | null;
  due_date: string | null;
  position: number;
  estimated_hours: number;
  logged_hours: number;
  remaining_hours: number;
  subtask_count: number;
  resolved_subtask_count: number;
  labels: Label[];
  subtasks?: Task[];
  created_at: string;
  updated_at: string;
}

export interface TaskUpsertPayload {
  title: string;
  description: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  assignee_id: number | null;
  sprint_id: number | null;
  due_date: string | null;
  estimated_hours: number;
  logged_hours: number;
  label_ids: number[];
  create_default_subtasks?: boolean;
}

export type TaskBoard = Record<TaskStatus, Task[]>;
