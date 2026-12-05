import apiClient from "./client";

export interface Issue {
  id: string;
  issue_number: number;
  issue_key: string;
  title: string;
  description: string | null;
  project_id: string;
  issue_type_id: string;
  status_id: string;
  priority_id: string;
  reporter_id: string;
  assignee_id: string | null;
  due_date: string | null;
  created_at: string;
  updated_at: string;
}

export interface IssuePage {
  items: Issue[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface CreateIssueRequest {
  title: string;
  description?: string;
  issue_type_id: string;
  priority_id: string;
  due_date?: string;
}

export const issuesApi = {
  async getProjectIssues(projectId: string): Promise<IssuePage> {
    const response = await apiClient.get<IssuePage>(
      `/projects/${projectId}/issues`
    );
    return response.data;
  },

  async createIssue(
    projectId: string,
    data: CreateIssueRequest
  ): Promise<Issue> {
    const response = await apiClient.post<Issue>(
      `/projects/${projectId}/issues`,
      data
    );
    return response.data;
  },
};