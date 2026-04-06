import { User } from './user.model';


export interface Comment {
  id: number;
  task_id: number;
  author: User;
  content: string;
  created_at: string;
  updated_at: string;
}

