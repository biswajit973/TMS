import { User } from './user.model';


export interface Project {
  id: number;
  name: string;
  key: string;
  description: string | null;
  owner: User;
  owner_id?: number;
  created_at: string;
  updated_at: string;
}

