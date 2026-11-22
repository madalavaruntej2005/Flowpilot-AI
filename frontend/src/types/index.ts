export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_staff: boolean;
  organizations: {
    organization_id: string;
    organization_name: string;
    organization_slug: string;
    role: string;
  }[];
}

export interface Organization {
  id: string;
  name: string;
  slug: string;
  domain?: string;
  is_active: boolean;
  member_count: number;
}

export interface Agent {
  id: string;
  name: string;
  agent_type: 'SUPERVISOR' | 'EMAIL' | 'CRM' | 'CALENDAR' | 'TASK' | 'VERIFICATION';
  description: string;
  system_prompt: string;
  model_name: string;
  temperature: number;
  is_active: boolean;
  tools: {
    id: string;
    name: string;
    description: string;
    requires_approval: boolean;
  }[];
  execution_count: number;
}

export interface WorkflowRun {
  id: string;
  workflow?: string;
  workflow_name?: string;
  organization: string;
  status: 'PENDING' | 'RUNNING' | 'PAUSED_FOR_APPROVAL' | 'COMPLETED' | 'FAILED' | 'CANCELLED';
  original_request: string;
  thread_id: string;
  checkpoint_id?: string;
  execution_state: any;
  execution_report: string;
  pending_approvals_count: number;
  started_at: string;
  completed_at?: string;
  created_at: string;
  tasks: {
    id: string;
    task_name: string;
    status: string;
    agent_name?: string;
    output_data?: any;
    created_at: string;
  }[];
  events: {
    id: string;
    event_type: string;
    message: string;
    timestamp: string;
  }[];
}

export interface Approval {
  id: string;
  organization: string;
  workflow_run: string;
  workflow_request: string;
  agent_name: string;
  action_type: string;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'EDITED_AND_APPROVED';
  customer_info: any;
  payload: any;
  proposed_changes: any;
  rejection_reason?: string;
  approved_by_email?: string;
  approved_at?: string;
  created_at: string;
}

export interface Integration {
  id: string;
  organization: string;
  provider: 'GMAIL' | 'GOOGLE_CALENDAR' | 'HUBSPOT' | 'SLACK';
  provider_name: string;
  account_email: string;
  is_connected: boolean;
  health_status: 'HEALTHY' | 'DEGRADED' | 'DISCONNECTED';
  last_synced_at?: string;
}

export interface BusinessTask {
  id: string;
  title: string;
  description: string;
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT';
  status: 'TODO' | 'IN_PROGRESS' | 'COMPLETED' | 'CANCELLED';
  due_date?: string;
  created_at: string;
}

export interface OverviewAnalytics {
  total_workflows: number;
  active_workflows: number;
  completed_workflows: number;
  failed_workflows: number;
  success_rate: number;
  pending_approvals: number;
  completed_tasks: number;
  total_tasks: number;
  total_agents: number;
  connected_integrations: number;
  total_tokens: number;
  total_cost: number;
  estimated_hours_saved: number;
  recent_executions: {
    id: string;
    original_request: string;
    status: string;
    created_at: string;
    completed_at?: string;
  }[];
}
