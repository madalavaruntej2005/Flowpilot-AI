import { User, Organization, Agent, WorkflowRun, Approval, Integration, BusinessTask, OverviewAnalytics } from '../types';

const API_BASE = '/api/v1';

class ApiService {
  private token: string | null = localStorage.getItem('flowpilot_access_token');
  private orgId: string | null = localStorage.getItem('flowpilot_org_id');

  setToken(token: string | null) {
    this.token = token;
    if (token) localStorage.setItem('flowpilot_access_token', token);
    else localStorage.removeItem('flowpilot_access_token');
  }

  setOrgId(id: string | null) {
    this.orgId = id;
    if (id) localStorage.setItem('flowpilot_org_id', id);
    else localStorage.removeItem('flowpilot_org_id');
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    if (this.orgId) {
      headers['X-Organization-ID'] = this.orgId;
    }

    const res = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    });

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.errors?.detail || errData.message || `Request failed with status ${res.status}`);
    }

    return res.json();
  }

  // Authentication
  async login(email: string, password: string) {
    const data = await this.request<any>('/auth/login/', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    if (data.tokens?.access) {
      this.setToken(data.tokens.access);
    }
    return data;
  }

  async getCurrentUser() {
    return this.request<{ success: boolean; user: User }>('/auth/me/');
  }

  // Analytics
  async getOverview() {
    return this.request<OverviewAnalytics>('/analytics/overview/');
  }

  // Agents
  async getAgents() {
    const res = await this.request<{ results: Agent[] }>('/agents/');
    return res.results || res;
  }

  // Workflows
  async getWorkflows() {
    const res = await this.request<{ results: any[] }>('/workflows/');
    return res.results || res;
  }

  async runWorkflow(instruction: string) {
    // Get default workflow first
    const wfs = await this.getWorkflows();
    const wfId = Array.isArray(wfs) && wfs.length > 0 ? wfs[0].id : 'default';
    return this.request<WorkflowRun>(`/workflows/${wfId}/run/`, {
      method: 'POST',
      body: JSON.stringify({ instruction }),
    });
  }

  async getWorkflowRuns() {
    const res = await this.request<{ results: WorkflowRun[] }>('/workflow-runs/');
    return res.results || res;
  }

  async getWorkflowRunDetails(id: string) {
    return this.request<WorkflowRun>(`/workflow-runs/${id}/`);
  }

  async resumeWorkflowRun(id: string) {
    return this.request<WorkflowRun>(`/workflow-runs/${id}/resume/`, {
      method: 'POST',
    });
  }

  // Approvals
  async getApprovals(status?: string) {
    const q = status ? `?status=${status}` : '';
    const res = await this.request<{ results: Approval[] }>(`/approvals/${q}`);
    return res.results || res;
  }

  async approveAction(id: string, comments: string = 'Approved') {
    return this.request<Approval>(`/approvals/${id}/approve/`, {
      method: 'POST',
      body: JSON.stringify({ comments }),
    });
  }

  async rejectAction(id: string, reason: string) {
    return this.request<Approval>(`/approvals/${id}/reject/`, {
      method: 'POST',
      body: JSON.stringify({ reason }),
    });
  }

  async editAndApproveAction(id: string, payload: any, comments: string = 'Edited & approved') {
    return this.request<Approval>(`/approvals/${id}/edit-and-approve/`, {
      method: 'POST',
      body: JSON.stringify({ payload, comments }),
    });
  }

  // Integrations
  async getIntegrations() {
    const res = await this.request<{ results: Integration[] }>('/integrations/');
    return res.results || res;
  }

  async connectIntegration(provider: string, account_email?: string) {
    return this.request<Integration>(`/integrations/${provider.toLowerCase()}/connect/`, {
      method: 'POST',
      body: JSON.stringify({ account_email }),
    });
  }

  async testIntegration(id: string) {
    return this.request<{ success: boolean; message: string }>(`/integrations/${id}/test/`, {
      method: 'POST',
    });
  }

  // Business Tasks
  async getTasks() {
    const res = await this.request<{ results: BusinessTask[] }>('/tasks/');
    return res.results || res;
  }

  // Knowledge Base
  async searchKnowledge(query: string) {
    return this.request<{ query: string; total_matches: number; results: any[] }>('/knowledge/search/', {
      method: 'POST',
      body: JSON.stringify({ query }),
    });
  }
}

export const api = new ApiService();
