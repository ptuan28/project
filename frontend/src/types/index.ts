export type Role = "admin" | "student" | "company";

export interface User {
  id: number;
  email: string;
  role: Role;
  status: string;
  created_at: string;
  student?: {
    id: number;
    student_code: string;
    full_name: string;
    gender: string;
    department_id: number | null;
    gpa: number;
    skills?: string | null;
    phone?: string | null;
    bio?: string | null;
  } | null;
  company_id?: number | null;
}

export interface Department {
  id: number;
  code: string;
  name: string;
}

export interface Student {
  id: number;
  user_id: number;
  student_code: string;
  full_name: string;
  gender: string;
  department_id: number | null;
  gpa: number;
  skills?: string | null;
  phone?: string | null;
  bio?: string | null;
  email?: string | null;
  department_name?: string | null;
  department_code?: string | null;
}

export interface Company {
  id: number;
  name: string;
  description?: string | null;
  address?: string | null;
  website?: string | null;
  status: string;
}

export interface InternshipCycle {
  id: number;
  name: string;
  description?: string | null;
  start_date: string;
  end_date: string;
  deadline?: string | null;
  status: string;
}

export interface InternshipPosition {
  id: number;
  company_id: number;
  cycle_id: number;
  title: string;
  description?: string | null;
  requirements?: string | null;
  location?: string | null;
  quota: number;
  status: string;
  company_name?: string | null;
}

export interface MatchingRun {
  id: number;
  internship_cycle_id: number | null;
  dorm_cycle_id: number | null;
  run_type: "internship" | "dorm";
  algorithm: string;
  status: string;
  is_published: boolean;
  created_at: string;
  runtime_ms: number;
  metrics: Record<string, any> | null;
  notes?: string | null;
}

export interface AlgorithmInfo {
  code: string;
  key: string;
  name: string;
  objective: string;
  time_complexity: string;
  space_complexity: string;
  guarantees: string[];
  limitations: string[];
}

export interface DormCycle {
  id: number;
  name: string;
  description?: string | null;
  start_date: string;
  end_date: string;
  deadline?: string | null;
  group_policy: string;
  status: string;
}

export interface DormBuilding {
  id: number;
  name: string;
  address?: string | null;
  gender_policy: string;
}

export interface Room {
  id: number;
  building_id: number;
  room_number: string;
  floor: number;
  capacity: 2 | 4 | 6;
  gender_policy: string;
  status: string;
  building_name?: string | null;
}
