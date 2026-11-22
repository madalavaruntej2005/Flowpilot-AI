import { User, Organization, Agent, WorkflowRun, Approval, Integration, BusinessTask, OverviewAnalytics } from '../types';

const API_BASE = '/api/v1';

class ApiService {
  private token: string | null = localStorage.getItem('flowpilot_access_token');
  private orgId: string | null = localStorage.getItem('flowpilot_org_id');
  private authPromise: Promise<string | null> | null = null;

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

  /**
   * Automatically authenticate using pre-seeded administrator credentials if no token exists.
   */
  async ensureAuthenticated(): Promise<string | null> {
    if (this.token) {
      return this.token;
    }

    if (this.authPromise) {
      return this.authPromise;
    }

    this.authPromise = (async () => {
      try {
        const res = await fetch(`${API_BASE}/auth/login/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            email: 'admin@flowpilot.ai',
            password: 'FlowPilot2026!',
          }),
        });

        if (res.ok) {
          const data = await res.json();
          if (data.tokens?.access) {
            this.setToken(data.tokens.access);
            if (data.user?.organizations?.[0]?.organization_id) {
              this.setOrgId(data.user.organizations[0].organization_id);
            }
            return data.tokens.access;
          }
        }
      } catch (err) {
        console.warn('Auto-authentication fallback failed:', err);
      } finally {
        this.authPromise = null;
      }
      return null;
    })();

    return this.authPromise;
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    // If unauthenticated and not an auth call, automatically ensure authenticated
    if (!this.token && !endpoint.startsWith('/auth/')) {
      await this.ensureAuthenticated();
    }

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

    let res = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers,
    });

    // If 401 Unauthorized (token expired or invalidated), re-authenticate and retry once
    if (res.status === 401 && !endpoint.startsWith('/auth/')) {
      this.token = null;
      localStorage.removeItem('flowpilot_access_token');
      const refreshedToken = await this.ensureAuthenticated();
      if (refreshedToken) {
        headers['Authorization'] = `Bearer ${refreshedToken}`;
        res = await fetch(`${API_BASE}${endpoint}`, {
          ...options,
          headers,
        });
      }
    }

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      const errorMsg =
        errData.errors?.detail ||
        errData.detail ||
        (Array.isArray(errData.errors?.non_field_errors) ? errData.errors.non_field_errors[0] : null) ||
        errData.message ||
        `Request failed with status ${res.status}`;
      throw new Error(errorMsg);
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
      if (data.user?.organizations?.[0]?.organization_id) {
        this.setOrgId(data.user.organizations[0].organization_id);
      }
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
    const res = await this.request<any>('/agents/');
    return res.results || res;
  }

  // Workflows
  async getWorkflows() {
    const res = await this.request<any>('/workflows/');
    return res.results || res;
  }

  async runWorkflow(instruction: string) {
    const wfs = await this.getWorkflows();
    const wfList = Array.isArray(wfs) ? wfs : (wfs?.results || []);
    const wfId = wfList.length > 0 ? wfList[0].id : null;

    if (!wfId) {
      throw new Error('No active workflow found. Please ensure demo workflows are seeded.');
    }

    return this.request<WorkflowRun>(`/workflows/${wfId}/run/`, {
      method: 'POST',
      body: JSON.stringify({ instruction }),
    });
  }

  async getWorkflowRuns() {
    const res = await this.request<any>('/workflow-runs/');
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
    const res = await this.request<any>(`/approvals/${q}`);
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
    const res = await this.request<any>('/integrations/');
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
    const res = await this.request<any>('/tasks/');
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
