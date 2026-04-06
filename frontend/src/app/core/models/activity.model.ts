import { User } from './user.model';


export interface ActivityLog {
  id: number;
  task_id: number | null;
  task_title?: string | null;
  project_id: number | null;
  project_name?: string | null;
  project_key?: string | null;
  user: User;
  action: string;
  field_changed: string | null;
  old_value: string | null;
  new_value: string | null;
  created_at: string;
}
